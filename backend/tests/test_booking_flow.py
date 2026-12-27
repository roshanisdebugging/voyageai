"""
Booking stage 2 checks (questions only; nothing saved, nothing sent). App DB = SQLite, Redis = local, model simulated.
Screen (WS booking:* and REST) and voice (run_agent) share one Redis state; every service combination; "aap decide
karo" at every service question; invalid names / ages / phones; child 25 and adult 10 asked to confirm; phone
read-back yes and no; change one part at the review; "abhi nahi" at every step; resume; TTL expiry; another user
refused; Devanagari / Hinglish / English; logs without names or numbers; the app database unchanged.
Run from backend/: python -m tests.test_booking_flow
"""
import hashlib
import io
import itertools
import logging
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
os.environ["VOICE_TTS_ENABLED"] = "false"
os.environ.pop("VOICE_DEBUG_STORE", None)

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine, text as sql  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'booking.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import main  # noqa: E402
from routers import ws_app  # noqa: E402
import openai_client  # noqa: E402
import booking_flow as BF  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from models_trip import TripModel  # noqa: E402
from redis_client import redis_conn  # noqa: E402
from trip_lifecycle import today_ist  # noqa: E402
from voice import agent, booking_voice as V, pending as P  # noqa: E402

ws_app.SessionLocal = database.SessionLocal


async def _no_ws_limit(*a, **k):   # this script sends a few hundred frames a minute; the limiter is tested elsewhere
    return None


ws_app.check_ws_rate_limit = _no_ws_limit
database.Base.metadata.create_all(bind=database.engine)
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


TODAY = today_ist()
d = lambda n: (TODAY + timedelta(days=n)).isoformat()  # noqa: E731
NOW = datetime.now(timezone.utc).isoformat()

client = TestClient(main.app)
client.__enter__()
toks = {}
for who in ("A", "B"):
    r = client.post("/api/auth/register", json={"name": f"Asha {who}k", "email": f"bk{who.lower()}_{uuid.uuid4().hex[:6]}@example.com",
                                                "password": "secret123"})
    toks[who] = (r.json()["token"], r.json()["user"]["id"])
client.cookies.clear()
tok_a, uid_a = toks["A"]
tok_b, uid_b = toks["B"]


def make_trip(uid, adults, children, start=5, past=False):
    tid = f"trip_bk_{uuid.uuid4().hex[:8]}"
    travelers = [{"id": f"tr_{i}", "name": f"Adult {i}", "type": "ADULT"} for i in range(adults)] + \
                [{"id": f"tc_{i}", "name": f"Child {i}", "type": "CHILD"} for i in range(children)]
    with database.SessionLocal() as db:
        db.add(TripModel(id=tid, user_id=uid, title="Goa", status="PLANNING",
                         start_date=d(-6 if past else start), end_date=d(-3 if past else start + 2), total_days=3,
                         destination={"name": "Goa"}, travelers=travelers, budget={"targetAmount": 50000},
                         created_at=NOW, updated_at=NOW, itinerary_status="READY"))
        db.commit()
    return tid


T1 = make_trip(uid_a, 1, 0)        # one adult (the account holder)
T2 = make_trip(uid_a, 2, 1)        # two adults + one child
T_PAST = make_trip(uid_a, 1, 0, past=True)
T_B = make_trip(uid_b, 1, 0)
T3 = make_trip(uid_a, 2, 0)        # two adults (BR-1005: flight + hotel, review edits)


def close_requests():
    """Stage 3: this flow test starts many flows on the same trips; a saved open request would block the next one.
    (Saving and the one-open-request rule are tested on local Postgres in test_booking_requests.)"""
    with database.engine.begin() as c:
        c.execute(sql("UPDATE booking_requests SET status = 'cancelled' WHERE status IN ('new', 'contacted')"))


def db_snapshot():
    """Every table's rows, hashed: the booking flow changes nothing but booking_requests (stage 3)."""
    out = {}
    with database.engine.connect() as c:
        for table in sorted(t for t in database.Base.metadata.tables if t != "booking_requests"):
            rows = c.execute(sql(f'SELECT * FROM "{table}"')).fetchall()
            out[table] = hashlib.sha256(repr(sorted(map(repr, rows))).encode()).hexdigest()
    return out


def ws(token, action, payload):
    with client.websocket_connect("/ws/app") as sock:
        sock.send_json({"id": "x", "action": action, "payload": {**payload, "token": token}})
        while True:
            f = sock.receive_json()
            if f.get("id") == "x":
                return f


def wsd(action, trip, token=tok_a, **payload):
    if action == "booking:start":
        close_requests()
    f = ws(token, action, {"trip_id": trip, **payload})
    return f["data"] if f["status"] == 200 else {"_status": f["status"], "_error": f["error"]}


def ans(trip, value, token=tok_a):
    g = wsd("booking:get", trip, token)
    if "question" not in g:
        print("DEBUG get:", g)
    q = g["question"]
    return wsd("booking:answer", trip, token, question=q, value=value)


def key(uid, trip):
    return f"booking:flow:{uid}:{trip}"


log_buf = io.StringIO()
_h = logging.StreamHandler(log_buf)
for name in ("booking", "voice"):
    logging.getLogger(name).addHandler(_h)
    logging.getLogger(name).setLevel(logging.INFO)

BEFORE = db_snapshot()

# ---------------- pure rules
check("name: Roman letters and spaces", BF.clean_name("  Rahul   Sharma ") == "Rahul Sharma")
check("name: Devanagari with vowel marks", BF.clean_name("राहुल शर्मा") == "राहुल शर्मा")
check("name: digits / symbols / 1 letter / 61 chars refused",
      [BF.clean_name(x) for x in ("Rahul123", "Rahul_S", "R", "A" * 61, "", "R@hul")] == [None] * 6)
check("phone: 10 digits, +91, 0 prefix, spaces", [BF.normalize_phone(x) for x in
      ("9876543210", "+91 98765 43210", "09876543210", "919876543210", "98765-43210")] == ["9876543210"] * 5)
check("phone: letters, 9 digits, starts with 5, 11 digits refused", [BF.normalize_phone(x) for x in
      ("98765abc10", "987654321", "5876543210", "98765432101", "")] == [None] * 5)
check("age: whole numbers 0..110 only", [BF.parse_age(x) for x in (0, "34", 110, 111, -1, "3.5", "abc", True)]
      == [0, 34, 110, None, None, None, None, None])
check("read-back digit by digit", BF.spaced_digits("9876543210") == "9 8 7 6 5, 4 3 2 1 0")

# spoken words
check("phone words: Hinglish", V.phone_digits("nau aath saat chhe paanch chaar teen do ek shunya") == "9876543210")
check("phone words: Devanagari", V.phone_digits("नौ आठ सात छह पांच चार तीन दो एक शून्य") == "9876543210")
check("phone words: English + double", V.phone_digits("nine eight seven six double five four three two one") == "9876554321")
check("phone words: digits with +91 and filler", BF.normalize_phone(V.phone_digits("mera number hai +91 98765 43210")) == "9876543210")
check("phone words: Devanagari digits", BF.normalize_phone(V.phone_digits("९८७६५ ४३२१०")) == "9876543210")
check("phone words: other words -> not read by code", V.phone_digits("Rahul ka number") is None)
check("numbers: 34 / thirty four / चौंतीस / chaubees", [V.numbers_in(V.tokens(x)) for x in ("34 saal", "thirty four", "चौंतीस साल", "chaubees")]
      == [[34], [34], [34], [24]])
check("name+age: 'Mera naam Rahul Sharma hai, 34 saal'", V.name_and_age("Mera naam Rahul Sharma hai, 34 saal") == ("Rahul Sharma", 34, False))
check("name+age: 'प्रिया, उम्र तीस'", V.name_and_age("प्रिया, उम्र तीस") == ("प्रिया", 30, False))
check("name+age: an unknown number word next to 'saal' -> unsure", V.name_and_age("Rahul chautees saal")[2] is True)
check("trigger: Hinglish / Devanagari / English", all(V.is_trigger(x) for x in
      ("book karwana hai", "hotel book karo", "मुझे ट्रेन बुक करनी है", "book a flight please", "होटल बुक करो")))
check("trigger: cab / taxi / table bookings are not ours", not any(V.is_trigger(x) for x in
      ("cab book karo", "taxi book kar do", "restaurant mein table book karo", "कैब बुक करो", "Hawa Mahal kahan hai")))
check("cancel words", all(V.is_cancel(x) for x in ("abhi nahi", "chhodo", "cancel", "अभी नहीं", "रहने दो", "not now"))
      and not any(V.is_cancel(x) for x in ("nahi", "tatkal nahi chahiye", "नहीं")))
check("services: one / several / all", [V.services_in(V.tokens(x)) for x in ("hotel", "flight aur train", "teeno", "ट्रेन और होटल")]
      == [["hotel"], ["flight", "train"], ["flight", "train", "hotel"], ["train", "hotel"]])
C = V.parse_choice
check("choices: times", [C("flight_time", x) for x in ("subah", "शाम को", "late night", "dopahar ke baad", "aap decide karo")]
      == ["morning", "evening", "night", "afternoon", "any"])
check("choices: two times -> no guess", C("train_time", "subah ya shaam") is None)
check("choices: train class", [C("train_class", x) for x in ("sleeper", "3AC", "third AC", "थर्ड एसी", "2 tier", "first class", "koi bhi")]
      == ["SL", "3A", "3A", "3A", "2A", "1A", "any"], [C("train_class", x) for x in ("sleeper", "3AC", "third AC", "थर्ड एसी", "2 tier", "first class", "koi bhi")])
check("choices: hotel type", [C("hotel_type", x) for x in ("budget", "3 star", "4-star se upar", "फाइव स्टार", "सस्ता", "aap dekh lo")]
      == ["budget", "3star", "4plus", "4plus", "budget", "any"])
check("choices: rooms", [C("hotel_rooms", x) for x in ("do kamre", "3", "एक कमरा", "aap decide karo")] == [2, 3, 1, "any"])
check("choices: yes / no / decide", [C("train_tatkal", x) for x in ("haan chalega", "nahi", "नहीं चाहिए", "aap decide karo")]
      == ["yes", "no", "no", "any"])
check("choices: 'koi bhi nahi' is a no, not 'any'", C("train_tatkal", "koi bhi nahi") == "no")
check("choices: airline", [C("flight_airline", x) for x in ("jo sasta mile", "IndiGo", "koi khaas airline", "you decide")]
      == ["cheapest", "IndiGo", "__ask_airline__", "any"])

# ---------------- screen: every service combination, "aap decide karo" at every service question
combos = [list(c) for n in (1, 2, 3) for c in itertools.combinations(BF.SERVICES, n)]
for combo in combos:
    v = wsd("booking:start", T1)
    ok = v.get("question") == "services" and v["progress"]["label"] == "1 of %d" % 4 and v["testNote"].startswith("Test version")
    v = ans(T1, combo)
    asked = []
    while v.get("kind") == "choice":
        asked.append(v["question"])
        v = ans(T1, "any")
    want = [q for s_ in BF.SERVICES if s_ in combo for q in BF.SERVICE_QUESTIONS[s_]]
    ok = ok and asked == want
    ok = ok and v["question"] == "t0_name" and not v["choices"] and v.get("accountName") == "Asha Ak"   # nothing prefilled
    v = ans(T1, "Asha Ak")          # what tapping "Mera naam" then "Aage" sends
    v = ans(T1, "34")
    v = ans(T1, "+91 98765 43210")
    ok = ok and v["question"] == "phone_ok" and "9 8 7 6 5, 4 3 2 1 0" in v["prompt"]
    v = ans(T1, "yes")
    ok = ok and v["question"] == "review" and v["consent"] == BF.CONSENT["en"]
    ok = ok and any(line["part"] == "traveller:0" and line["text"] == "Asha Ak (34)" for line in v["summary"])
    ok = ok and not any("bujurg" in line["text"].lower() or "elderly" in line["text"].lower() for line in v["summary"])
    v = ans(T1, "yes")
    ok = ok and v.get("finished") and re.fullmatch(r"Your request is saved: BR-\d+\. This is a test for now; it was not sent to the partner\.", v["message"])         and v["request"]["status"] == "new" and not redis_conn.exists(key(uid_a, T1))
    check(f"screen: {'+'.join(combo)} -> only its questions, 'any' accepted, review, test message, state deleted", ok, asked)

# invalid answers + confirm-once ages + read-back no + change one part
v = wsd("booking:start", T2, services=["hotel"])
check("screen: the card's service starts straight at its questions", v["question"] == "hotel_type")
check("screen: progress '2 of 5' (services, hotel, travellers, phone, review)", v["progress"]["label"] == "2 of 5")
v = ans(T2, "5star")
check("screen: a value outside the choices is refused", v["errorCode"] == "choice_invalid" and v["question"] == "hotel_type")
v = ans(T2, "3star")
v = ans(T2, "12")
check("screen: rooms 12 refused (1 to 9)", v["errorCode"] == "rooms_invalid")
v = ans(T2, "2")
check("screen: hotel asks only type and rooms, then traveller 1 with nothing prefilled ('Mera naam' only on tap)",
      v["question"] == "t0_name" and not v["choices"] and v.get("accountName") == "Asha Ak" and not v.get("error"))
for bad in ("Rahul123", "R", "Rahul_S", "A" * 61):
    v = ans(T2, bad)
    check(f"screen: name {bad[:12]!r} refused", v["errorCode"] == "name_invalid" and v["question"] == "t0_name")
v = ans(T2, "any")
check("screen: 'aap decide karo' for a name is refused", v["errorCode"] == "decide_not_allowed")
v = ans(T2, "Rahul Sharma")
for bad in ("abc", "111", "-1", "3.5"):
    v = ans(T2, bad)
    check(f"screen: age {bad!r} refused", v["errorCode"] == "age_invalid")
v = ans(T2, "10")
check("screen: adult aged 10 -> asked to confirm", v["question"] == "t0_age_confirm" and "adult" in v["prompt"])
v = ans(T2, "no")
check("screen: 'no' asks the age again", v["question"] == "t0_age")
v = ans(T2, "40")
v = ans(T2, "Priya")
v = ans(T2, "38")
v = ans(T2, "Aryan")
v = ans(T2, "25")
check("screen: child aged 25 -> asked to confirm", v["question"] == "t2_age_confirm" and "child" in v["prompt"])
v = ans(T2, "yes")
check("screen: 'yes' keeps 25 and moves on", v["question"] == "phone")
for bad in ("98765abc10", "987654321", "5876543210"):
    v = ans(T2, bad)
    check(f"screen: phone {bad} refused", v["errorCode"] == "phone_invalid")
v = ans(T2, "9876543210")
v = ans(T2, "no")
check("screen: read-back 'no' asks the phone again", v["question"] == "phone")
v = ans(T2, "07654321098")
check("screen: new number read back", v["question"] == "phone_ok" and "7 6 5 4 3, 2 1 0 9 8" in v["prompt"])
v = ans(T2, "yes")
check("screen: review lists the 3 travellers, one editable line each", v["question"] == "review"
      and [l["part"] for l in v["summary"] if l["part"].startswith("traveller:")] == ["traveller:0", "traveller:1", "traveller:2"]
      and next(l["text"] for l in v["summary"] if l["part"] == "traveller:2") == "Aryan (25)")
v = ans(T2, "change:hotel")
check("screen: change hotel -> only the hotel questions again", v["question"] == "hotel_type")
v = ans(T2, "4plus"); v = ans(T2, "1")
check("screen: ...then straight back to the review (travellers and phone kept)", v["question"] == "review"
      and next(l["text"] for l in v["summary"] if l["part"] == "traveller:0") == "Rahul Sharma (40)" and next(l["text"] for l in v["summary"] if l["part"] == "phone") == "76543 21098")
v = ans(T2, "no")
check("screen: 'no' at the review asks what to change", v["question"] == "change" and len(v["choices"]) == 6)
v = ans(T2, "change:flight")
check("screen: changing to a new service adds its questions", v["question"] == "flight_time" and v["progress"]["total"] == 6)
v = wsd("booking:back", T2)
check("screen: Back from the first service question shows the services again, still selected",
      v["question"] == "services" and v["selected"] == ["flight", "hotel"], (v.get("question"), v.get("selected")))
v = ans(T2, ["flight", "hotel"])
check("screen: ...and Next keeps going (hotel answers kept)", v["question"] == "flight_time")
v = wsd("booking:answer", T2, question="hotel_type", value="budget")
check("screen: an answer to a stale question is refused", v["errorCode"] == "stale")

# resume, TTL
ttl = redis_conn.ttl(key(uid_a, T2))
check("state: kept 2 hours in Redis", 7000 < ttl <= 7200, ttl)
q_before = wsd("booking:get", T2)["question"]
check("state: leaving and coming back resumes at the same step", wsd("booking:start", T2)["question"] == q_before)
redis_conn.delete(key(uid_a, T2))           # what the 2-hour TTL does
v = wsd("booking:get", T2)
check("state: after expiry the screen sees no flow (the card offers again)", v["active"] is False and v["offer"])
v = wsd("booking:answer", T2, question=q_before, value="x")
check("state: an answer after expiry is not applied", v["active"] is False and v.get("expired"))
check("state: starting again is fresh", wsd("booking:start", T2)["question"] == "services")

# "abhi nahi" at every step (screen)
wsd("booking:cancel", T2)
steps_seen = []
for stop_at in range(0, 12):
    wsd("booking:start", T2)
    vals = [["train", "hotel"], "any", "any", "yes", "budget", "2", "Rahul", "40", "Priya", "38", "Aryan", "8"]
    for val in vals[:stop_at]:
        ans(T2, val)
    steps_seen.append(wsd("booking:get", T2)["question"])
    r = wsd("booking:cancel", T2)
    if r.get("cancelled") is not True or redis_conn.exists(key(uid_a, T2)):
        break
check("screen: 'Abhi nahi' at every step discards the state", len(steps_seen) == 12 and not redis_conn.exists(key(uid_a, T2)), steps_seen)

# another user, past trip, REST
wsd("booking:start", T1)
f = ws(tok_b, "booking:get", {"trip_id": T1})
check("another user: WS booking:get on A's trip refused", f["status"] == 404 and f["data"] is None, f["status"])
f = ws(tok_b, "booking:answer", {"trip_id": T1, "question": "services", "value": ["hotel"]})
check("another user: WS booking:answer on A's trip refused, A's state untouched", f["status"] == 404
      and wsd("booking:get", T1)["question"] == "services")
f = ws(tok_b, "booking:cancel", {"trip_id": T1})
check("another user: WS booking:cancel refused, A's state kept", f["status"] == 404 and redis_conn.exists(key(uid_a, T1)))
H = lambda t: {"Authorization": f"Bearer {t}"}  # noqa: E731
check("another user: REST GET refused", client.get(f"/api/trips/{T1}/booking", headers=H(tok_b)).status_code == 404)
check("another user: REST answer refused", client.post(f"/api/trips/{T1}/booking/answer", headers=H(tok_b),
                                                       json={"question": "services", "value": ["hotel"]}).status_code == 404)
check("another user: REST cancel refused", client.delete(f"/api/trips/{T1}/booking", headers=H(tok_b)).status_code == 404
      and redis_conn.exists(key(uid_a, T1)))
check("logged out: REST refused", client.get(f"/api/trips/{T1}/booking").status_code == 401)
r = client.post(f"/api/trips/{T1}/booking/answer", headers=H(tok_a), json={"question": "services", "value": ["train"]})
check("REST: the owner can answer (same state as WS)", r.status_code == 200 and r.json()["question"] == "train_class"
      and wsd("booking:get", T1)["question"] == "train_class")
r = client.post(f"/api/trips/{T1}/booking/back", headers=H(tok_a))
check("REST: Back", r.status_code == 200 and r.json()["question"] == "services")
r = client.delete(f"/api/trips/{T1}/booking", headers=H(tok_a))
check("REST: cancel deletes the state", r.status_code == 200 and not redis_conn.exists(key(uid_a, T1)))
r = client.post(f"/api/trips/{T_PAST}/booking/start", headers=H(tok_a), json={})
check("past trip: refused", r.status_code == 400 and r.json()["detail"]["code"] == "trip_past")

# ---------------- voice
TRIP1 = agent.TripInfo(title="Goa", start_date=d(5), end_date=d(7), id=T1)
TRIP2 = agent.TripInfo(title="Goa", start_date=d(5), end_date=d(7), id=T2)


class FakeTools:
    queue, calls = [], []

    def __call__(self, messages, tools, **kw):
        FakeTools.calls.append([t["function"]["name"] for t in tools])
        if not FakeTools.queue:
            return {"content": "Model reply.", "tool_calls": []}
        name, args = FakeTools.queue.pop(0)
        return {"content": None, "tool_calls": [{"name": name, "arguments": args}]}


fake = FakeTools()


def say(text, conv, trip=TRIP2, user=None, stt="hi"):
    close_requests()
    return agent.run_agent(text, stt, user_id=user or uid_a, conversation_id=conv, screen="/trip", trip=trip,
                           redis_conn=redis_conn)


with mock.patch.object(openai_client, "chat_tools", fake):
    for t in (T1, T2):
        redis_conn.delete(key(uid_a, t))
    FakeTools.calls = []
    r = say("book karwana hai", "conv_nt", trip=None)
    check("voice: no open trip -> 'Pehle trip kholiye' (no model call)", r.reply_text == "Pehle trip kholiye." and not FakeTools.calls)
    r = say("cab book karo", "conv_cab", trip=TRIP2)
    check("voice: 'cab book karo' is not ours (goes to the model as before)", r.action != "booking" and FakeTools.calls)

    # Hinglish, hotel, 2 adults + 1 child
    FakeTools.calls = []
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    agent.clear_memory(redis_conn, uid_a, CV)
    lines = []

    def turn(text, **kw):
        r = say(text, CV, **kw)
        lines.append((text, r.reply_text))
        print("   ", text, "->", r.reply_text)
        return r

    r = turn("hotel book karwana hai")
    check("voice hi: trigger with a service -> its first question", r.action == "booking"
          and r.reply_text.startswith("Hotel kaisa chahiye")
          and r.ui_actions == [{"type": "navigate", "to": "/trip/booking"}, {"type": "refresh", "what": "booking"}])
    check("voice hi: the screen sees the same state", wsd("booking:get", T2)["question"] == "hotel_type")
    r = turn("aap decide karo")
    check("voice hi: 'aap decide karo' -> next question", r.reply_text.startswith("Kitne kamre"))
    r = turn("do kamre")
    check("voice hi: no elderly question; the traveller step opens with one line; no name offered",
          r.reply_text == "Ab yatriyon ke naam aur umar. Yatri 1 ka naam?", r.reply_text)
    r = turn("haan")
    check("voice hi: a bare 'haan' is never taken as the account holder (or as a name)",
          r.reply_text == "Samajh nahi aaya. Yatri 1 ka naam?" and BF.load(redis_conn, uid_a, T2).travellers[0]["name"] is None, r.reply_text)
    r = turn("Ramesh")
    check("voice hi: the name said is used", r.reply_text == "Ramesh ki umar?")
    r = turn("10 saal")
    check("voice hi: adult aged 10 -> confirm once", "bade yatri ki jagah" in r.reply_text)
    r = turn("nahi")
    check("voice hi: 'nahi' asks the age again", r.reply_text == "Ramesh ki umar?")
    r = turn("34 saal")
    r = turn("Priya, 30 saal")
    check("voice hi: name + age in one sentence fill both", r.reply_text == "Bachche 1 ka naam?", r.reply_text)
    r = turn("R")
    check("voice hi: a one-letter name -> the name rule + the question again",
          r.reply_text == "Naam mein sirf akshar ho sakte hain, 2 se 60 tak. Bachche 1 ka naam?", r.reply_text)
    r = turn("Aryan")
    r = turn("pachchees")
    check("voice hi: child aged 25 -> confirm once", "bachche ki jagah" in r.reply_text and "25" in r.reply_text)
    r = turn("haan")
    check("voice hi: phone asked", r.reply_text.startswith("Ek mobile number"))
    r = turn("paanch aath saat chhe paanch chaar teen do ek shunya")
    check("voice hi: number starting with 5 refused, the 10-digit rule said once",
          r.reply_text == "Ye number sahi nahi lagta. 10 digit ka mobile number boliye, jo 6, 7, 8 ya 9 se shuru ho."
          and r.reply_text.count("10 digit") == 1, r.reply_text)
    r = turn("nau aath saat chhe paanch chaar teen do ek")
    check("voice hi: 9 digits refused", r.reply_text.startswith("Ye number sahi nahi lagta"))
    r = turn("nau aath saat chhe paanch chaar teen do ek shunya")
    check("voice hi: read back digit by digit", r.reply_text == "Number: 9 8 7 6 5, 4 3 2 1 0. Sahi hai?")
    r = turn("nahi, 9 1 2 3 4 5 6 7 8 9")
    check("voice hi: 'nahi' + a new number -> the new number read back", r.reply_text == "Number: 9 1 2 3 4, 5 6 7 8 9. Sahi hai?")
    r = turn("haan")
    check("voice hi: review read out short, natural, no names",
          r.reply_text == "Hotel jo mile, do kamre. Teen yatri. Phone 91234 56789. Details booking partner ko bheji jayengi. Sahi hai?",
          r.reply_text)
    r = turn("nahi, hotel badalna hai")
    check("voice hi: a change at the review goes back to that part only", r.reply_text.startswith("Hotel kaisa chahiye"))
    r = turn("3 star"); r = turn("ek kamra")
    check("voice hi: then the review again", r.reply_text.startswith("Hotel 3-star, ek kamra. Teen yatri."), r.reply_text)
    r = turn("haan")
    check("voice hi: finish -> 'Aapki request save ho gayi hai: BR-…' and the state is deleted",
          re.fullmatch(r"Aapki request save ho gayi hai: BR-\d+\. Abhi ye test hai, partner ko nahi bheji gayi\.", r.reply_text)
          and not redis_conn.exists(key(uid_a, T2)), r.reply_text)
    check("voice hi: the model was called once only (for the one-letter name code couldn't accept)",
          FakeTools.calls == [["booking_answer"]], FakeTools.calls)
    mem = " ".join(m["content"] for m in agent.load_memory(redis_conn, uid_a, CV))
    check("voice: booking turns are not kept in the voice memory", "Priya" not in mem and "9123" not in mem and "Aryan" not in mem)

    # Devanagari, train, 1 adult
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    seq = [("मुझे ट्रेन बुक करनी है", "Train mein kaunsi class"), ("थर्ड एसी", "Train kis time"), ("शाम", "Tatkal chalega?"),
           ("नहीं", "Ab yatriyon ke naam aur umar. Yatri 1 ka naam?"), ("राहुल शर्मा", "राहुल शर्मा ki umar?"),
           ("चौंतीस साल", "Ek mobile number"), ("नौ आठ सात छह पांच चार तीन दो एक शून्य", "Number: 9 8 7 6 5, 4 3 2 1 0"),
           ("हां", "Train 3AC, shaam, Tatkal nahi. Ek yatri."), ("हां", "Aapki request save ho gayi hai: BR-")]
    bad = [(t, r.reply_text) for t, want in seq for r in [say(t, CV, trip=TRIP1)] if not r.reply_text.startswith(want)]
    check("voice Devanagari: train flow end to end", not bad and not redis_conn.exists(key(uid_a, T1)), bad)

    # English, flight + train, 1 adult
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    seq = [("I want to book a flight and a train", "What time for the flight"), ("morning", "Any particular airline"),
           ("IndiGo", "Which train class"), ("sleeper", "What time for the train"), ("you decide", "Is Tatkal okay"),
           ("yes", "Now the travellers' names and ages. Traveller 1's name?"), ("Asha", "How old is Asha"),
           ("thirty four", "Please give one mobile"),
           ("nine eight seven six five four three two one zero", "Number: 9 8 7 6 5, 4 3 2 1 0. Is that right?"),
           ("yes", "Flight morning, IndiGo. Train sleeper, any, Tatkal okay. 1 traveller."), ("yes", "Your request is saved: BR-")]
    bad = [(t, r.reply_text) for t, want in seq for r in [say(t, CV, trip=TRIP1, stt="en")] if not r.reply_text.startswith(want)]
    check("voice English: flight + train end to end", not bad and not redis_conn.exists(key(uid_a, T1)), bad)

    # "abhi nahi" at every step by voice
    answers = ["teeno", "subah", "jo sasta mile", "3AC", "raat", "haan", "budget", "do", "Ramesh", "34",
               "9876543210", "haan"]
    seen = []
    for stop in range(len(answers) + 1):
        CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
        say("book karwana hai", CV, trip=TRIP1)
        for a in answers[:stop]:
            say(a, CV, trip=TRIP1)
        seen.append(BF.current_question(BF.load(redis_conn, uid_a, T1)))
        r = say(["abhi nahi", "chhodo", "अभी नहीं", "cancel"][stop % 4], CV, trip=TRIP1)
        if r.reply_text not in ("Theek hai.", "Okay.") or redis_conn.exists(key(uid_a, T1)):
            break
    check("voice: 'abhi nahi' / chhodo / अभी नहीं / cancel at every step discards the state",
          len(seen) == len(answers) + 1 and seen[-1] == "review", seen)

    # resume, other conversation, window
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    say("hotel book karo", CV, trip=TRIP1)
    say("budget", CV, trip=TRIP1)
    FakeTools.calls = []
    r = say("Hawa Mahal kahan hai?", "conv_other", trip=TRIP1)
    check("voice: another conversation's unrelated question goes to the model (not captured)", r.action != "booking" and FakeTools.calls)
    r = say("booking jaari rakho", "conv_other", trip=TRIP1)
    check("voice: asking to book again resumes where it stopped", r.reply_text.startswith("Booking wahin se: Kitne kamre"), r.reply_text)
    st = BF.load(redis_conn, uid_a, T1)
    st.voice_asked_at -= V.ANSWER_WINDOW_S + 5
    BF.save(redis_conn, uid_a, st)
    FakeTools.calls = []
    r = say("do", "conv_other", trip=TRIP1)
    check("voice: after the answer window a turn is not captured", r.action != "booking")
    redis_conn.delete(key(uid_a, T1))
    r = say("book karwana hai", "conv_other", trip=TRIP1)
    check("voice: after TTL expiry it starts fresh", r.reply_text.startswith("Train, flight ya hotel"))
    r = say("aap decide karo", "conv_other", trip=TRIP1)
    check("voice: services can't be 'aap decide karo' -> asked again", r.reply_text.startswith("Samajh nahi aaya. Train, flight ya hotel"))

    # model only extracts, its output checked by code
    say("hotel", "conv_other", trip=TRIP1)
    for a in ("budget", "1"):
        say(a, "conv_other", trip=TRIP1)
    FakeTools.queue = [("booking_answer", {"name": "Rahul", "age": None, "phone_digits": None})]
    FakeTools.calls = []
    r = say("Rahul chautees saal", "conv_other", trip=TRIP1)
    check("voice: a sentence code can't read -> the model extracts (name said by the user accepted)",
          FakeTools.calls == [["booking_answer"]] and r.reply_text == "Rahul ki umar?", r.reply_text)
    FakeTools.queue = [("booking_answer", {"name": None, "age": 34, "phone_digits": None})]
    r = say("chautees", "conv_other", trip=TRIP1)
    check("voice: an age word code doesn't know -> the model's number, range-checked", r.reply_text.startswith("Ek mobile number"))
    st = BF.load(redis_conn, uid_a, T1)
    st.travellers[0]["name"] = None
    st.travellers[0]["age"] = None
    BF.save(redis_conn, uid_a, st)
    FakeTools.queue = [("booking_answer", {"name": "Rohit Verma", "age": None, "phone_digits": None})]
    r = say("Rahul chautees saal", "conv_other", trip=TRIP1)
    check("voice: a name the user did NOT say is never accepted from the model", BF.load(redis_conn, uid_a, T1).travellers[0]["name"] != "Rohit Verma")
    BF.cancel(redis_conn, uid_a, T1)

    # another user's voice can't touch A's flow
    wsd("booking:start", T1)
    r = say("book karwana hai", "conv_b", trip=agent.TripInfo(title="Goa", start_date=d(5), end_date=d(7), id=T1), user=uid_b)
    check("another user: voice with A's trip id never reads A's flow", not redis_conn.exists(key(uid_b, T1))
          and wsd("booking:get", T1)["question"] == "services")
    BF.cancel(redis_conn, uid_a, T1)

    # a waiting Confirm card no longer takes the booking's "haan"
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    P.save(redis_conn, uid_a, CV, "create_trip", "Goa trip")
    say("train book karo", CV, trip=TRIP1)
    check("voice: starting a booking drops a waiting Confirm card", P.get(redis_conn, uid_a, CV) is None)
    BF.cancel(redis_conn, uid_a, T1)


# ---------------- real voice test fixes: other scripts, repeated misses, natural spoken review
check("name: Ol Chiki / Bengali / Tamil refused as another script", [BF.name_problem(x) for x in ("ᱩᱢᱟᱱᱟᱛᱷ", "রাহুল", "ராகுல்")] == ["script"] * 3)
check("name: Latin and Devanagari with . - ' accepted", all(BF.clean_name(x) for x in ("R. K. Singh", "D'Souza", "Anne-Marie", "José", "श्री राम")))
check("airline: another script refused", BF.name_problem("ইন্ডিগো", BF.AIRLINE_MAX) == "script")
v = wsd("booking:start", T1, services=["hotel"])
for val in ("any", "1"):
    v = ans(T1, val)
v = ans(T1, "রাহুল")
check("screen: a Bengali name -> 'Naam English ya Hindi mein likhiye.', not stored", v["errorCode"] == "name_script"
      and v["error"] == "Naam English ya Hindi mein likhiye." and v["question"] == "t0_name")
v = ans(T1, "ராகுல்")
check("screen: a Tamil name -> the same message", v["errorCode"] == "name_script")
v = ans(T1, "Rahul Kumar")
check("screen: a Latin name accepted", v["question"] == "t0_age")
v = wsd("booking:back", T1)
v = ans(T1, "राहुल कुमार")
check("screen: a Devanagari name accepted", v["question"] == "t0_age" and v.get("prompt") == "राहुल कुमार ki umar?")
for val in ("34", "9876543210", "yes"):
    v = ans(T1, val)
v = ans(T1, "change:traveller:0")
check("screen review: one traveller's edit asks that name again (no account-name offer)", v["question"] == "t0_name" and not v["choices"])
v = ans(T1, "Rahul Verma"); v = ans(T1, "35")
check("screen review: ...then straight back to the review with the new name", v["question"] == "review"
      and next(l["text"] for l in v["summary"] if l["part"] == "traveller:0") == "Rahul Verma (35)")
wsd("booking:cancel", T1)

with mock.patch.object(openai_client, "chat_tools", fake):
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    FakeTools.calls = []
    say("train book karna hai", CV, trip=TRIP1)
    say("2AC", CV, trip=TRIP1)
    r1, r2, r3 = (say(t, CV, trip=TRIP1).reply_text for t in ("को.", "कुछ चाहिए।", "बैको."))
    check("misses 1: the usual reply", r1 == "Samajh nahi aaya. Train kis time chahiye? Subah, dopahar, shaam ya raat?", r1)
    check("misses 2: + the screen hint", r2 == r1 + " Aap screen par button bhi dabaa sakte hain.", r2)
    check("misses 3: offers 'aap decide karo'", r3 == "Kya main 'aap decide karo' maan loon?", r3)
    check("misses: the junk words were not accepted, no model call", BF.load(redis_conn, uid_a, T1).answers.get("train_time") is None
          and not FakeTools.calls)
    r = say("haan", CV, trip=TRIP1)
    check("misses: 'haan' to the offer stores 'any' and moves on", r.reply_text == "Tatkal chalega?"
          and BF.load(redis_conn, uid_a, T1).answers.get("train_time") == "any")
    r = say("को.", CV, trip=TRIP1)
    check("misses: the count starts again on a new question", r.reply_text == "Samajh nahi aaya. Tatkal chalega?", r.reply_text)
    r = say("nahi", CV, trip=TRIP1)
    say("Ramesh", CV, trip=TRIP1)
    say("34", CV, trip=TRIP1)
    BF.cancel(redis_conn, uid_a, T1)

    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    say("hotel book karo", CV, trip=TRIP1)
    for a in ("budget", "ek"):
        say(a, CV, trip=TRIP1)
    FakeTools.calls = []
    r1 = say("ᱩᱢᱟᱱᱟᱛᱷ", CV, trip=TRIP1).reply_text
    r2 = say("ᱩᱢᱟᱱᱟᱛᱷ", CV, trip=TRIP1).reply_text
    st = BF.load(redis_conn, uid_a, T1)
    check("Ol Chiki name 1st: 'Naam samajh nahi aaya. Dobara boliye, ya screen par type kar dijiye.'",
          r1 == "Naam samajh nahi aaya. Dobara boliye, ya screen par type kar dijiye.", r1)
    check("Ol Chiki name 2nd: only 'Screen par type kar dijiye.'", r2 == "Screen par type kar dijiye.", r2)
    check("Ol Chiki name: never stored, no model call", st.travellers[0]["name"] is None and not FakeTools.calls
          and "ᱩ" not in repr(st.__dict__))
    r = say("Umanath", CV, trip=TRIP1)
    check("after the misses a real name is still accepted", r.reply_text == "Umanath ki umar?")
    for a in ("abc xyz", "kuch nahi pata", "pata nahi"):
        r = say(a, CV, trip=TRIP1)
    check("age: 3rd miss -> 'Screen par type kar dijiye.' (no 'aap decide karo' for an age)", r.reply_text == "Screen par type kar dijiye.", r.reply_text)
    BF.cancel(redis_conn, uid_a, T1)

    # the exact review of the real test: under 25 words, no "key: value", no names
    st = BF.BookingState(trip_id="x", adults=2, children=0, services=["train", "hotel"],
                         answers={"train_class": "2A", "train_time": "morning", "train_tatkal": "any",
                                  "hotel_type": "3star", "hotel_rooms": 2},
                         travellers=[{"name": "Umanath", "age": 40}, {"name": "Sita", "age": 38}], phone="7439389068", phone_ok=True)
    spoken = BF.prompt_for(st, "review", "hi", spoken=True)
    check("spoken review: the real case", spoken == "Train 2AC, subah. Hotel 3-star, do kamre. Do yatri. Phone 74393 89068. "
          "Details booking partner ko bheji jayengi. Sahi hai?", spoken)
    worst = []
    for combo in combos:
        for lang_ in ("hi", "en"):
            st.services = combo
            st.answers.update({"flight_time": "any", "flight_airline": "Air India Express", "train_tatkal": "no"})
            text_ = BF.prompt_for(st, "review", lang_, spoken=True)
            worst.append((len(text_.split()), len(combo), text_))
    worst.sort()
    two = max(w for w, n, _ in worst if n <= 2)
    check("spoken review: at most 25 words with one or two services (long airline name, Tatkal said)", two <= 25, two)
    check("spoken review: at most 28 words with all three services", worst[-1][0] <= 28, worst[-1])
    worst = [(w, t) for w, _, t in worst]
    check("spoken review: no 'key: value' and no names", not any(":" in t or "Umanath" in t or "Sita" in t for _, t in worst))
    check("spoken review: 'aap decide karo' is said as 'jo mile'", "Flight jo mile, Air India Express." in worst[-1][1] or
          any("jo mile" in t for _, t in worst))
    check("words: real variants of time / class / hotel / yes-no", [V.parse_choice("flight_time", x) for x in ("सवेरे", "morning", "दोपहर में", "evening", "night", "रात्रि")]
          == ["morning", "morning", "afternoon", "evening", "night", "night"]
          and [V.parse_choice("train_class", x) for x in ("स्लीपर", "थ्री एसी", "3A", "टू एसी", "स्लिपर")] == ["SL", "3A", "3A", "2A", "SL"]
          and [V.parse_choice("hotel_type", x) for x in ("थ्री स्टार", "फाइव स्टार", "बजट")] == ["3star", "4plus", "budget"]
          and [V.parse_choice("train_tatkal", x) for x in ("ओके", "ठीक है", "bilkul", "नहीं चाहिए")] == ["yes", "yes", "yes", "no"])
    check("words: the junk transcripts stay unanswered", [V.parse_choice("train_time", x) for x in ("को.", "कुछ चाहिए।", "बैको.")] == [None] * 3)


# ---------------- no prefill, no elderly question: the elderly note comes from the ages (code)
NOTE1 = "1 yatri 60 saal ya usse upar hain; lift ya ground floor wala kamra dekhein."
check("hotel: only type and rooms", BF.SERVICE_QUESTIONS["hotel"] == ["hotel_type", "hotel_rooms"] and "hotel_elderly" not in BF.CHOICES
      and "hotel_elderly" not in BF.PROMPTS["hi"])
check("elderly age is one named constant (60)", BF.ELDERLY_AGE == 60)


def st_with(ages, services=("hotel",)):
    return BF.BookingState(trip_id="x", adults=len(ages), children=0, services=list(services),
                           answers={"hotel_type": "3star", "hotel_rooms": 1, "train_class": "SL", "train_time": "any", "train_tatkal": "no"},
                           travellers=[{"name": f"P{i}", "age": a} for i, a in enumerate(ages)], phone="9876543210", phone_ok=True)


def hotel_note(st):
    return next((l.get("note") for l in BF.summary_lines(st, "hi") if l["part"] == "hotel"), None)


check("ages 75 and 40 -> the note with n=1", BF.partner_notes(st_with([75, 40])) == [NOTE1] and hotel_note(st_with([75, 40])) == NOTE1)
check("ages 30 and 8 -> no note", BF.partner_notes(st_with([30, 8])) == [] and hotel_note(st_with([30, 8])) is None)
check("exactly 60 counts", BF.partner_notes(st_with([60, 59])) == [NOTE1])
check("two travellers 60+ -> n=2", BF.partner_notes(st_with([60, 82])) == [NOTE1.replace("1 yatri", "2 yatri")])
no_hotel = st_with([75, 40], services=("train",))
check("no hotel -> the review shows no note", not any(l.get("note") for l in BF.summary_lines(no_hotel, "hi")))
check("spoken review: no elderly / bujurg and no ages", not any(w in BF.prompt_for(st_with([75, 40]), "review", "hi", spoken=True)
                                                              for w in ("bujurg", "Bujurg", "75", "lift")))
log_buf.truncate(0); log_buf.seek(0)
v = wsd("booking:start", T1, services=["hotel"])
for val in ("any", "1", "Dadaji Sharma", "75", "9876543210", "yes"):
    v = ans(T1, val)
hl = next(l for l in v["summary"] if l["part"] == "hotel")
check("screen review: the note under the hotel summary, also in the partner notes", hl.get("note") == BF.partner_notes(st_with([75]), "en")[0]
      and v.get("partnerNotes") == [hl["note"]] and "Bujurg" not in hl["text"])
v = ans(T1, "yes")
flog = log_buf.getvalue()
check("logs: the note, names and ages are not logged (a count only)", "older_travellers=1" in flog
      and not any(w in flog for w in ("lift ya ground", "Dadaji", "75", "9876543210")), flog[-300:])
v = wsd("booking:start", T1, services=["hotel"])
v = ans(T1, "any"); v = ans(T1, "1")
check("screen: 'Mera naam' value only on traveller 1, nothing filled in", v.get("accountName") == "Asha Ak" and not v["choices"]
      and BF.load(redis_conn, uid_a, T1).travellers[0]["name"] is None)
wsd("booking:cancel", T1)


# ---------------- live card + opening the screen by voice + two voice fixes
from voice import pages as voice_pages  # noqa: E402
check("the booking route is NOT a page the model's navigate tool can open", "/trip/booking" not in voice_pages.ROUTES.values())
NAV = {"type": "navigate", "to": "/trip/booking"}
with mock.patch.object(openai_client, "chat_tools", fake):
    redis_conn.delete(key(uid_a, T2))
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    r = say("book karwana hai", CV)
    check("voice start: the reply opens the booking screen, then refreshes it", r.ui_actions == [NAV, {"type": "refresh", "what": "booking"}])
    card = wsd("booking:get", T2)["card"]
    check("card: all '-' at the start, services marked current, 'Now: what to book'",
          card["now"] == "Now: what to book" and [r_["key"] for r_ in card["rows"] if r_["current"]] == ["services"]
          and all(r_["value"] == "-" for r_ in card["rows"]), card)
    r = say("train aur hotel", CV)
    check("voice: the reply to the services answer opens the screen too", NAV in r.ui_actions)
    card = wsd("booking:get", T2)["card"]
    rows = {r_["key"]: r_ for r_ in card["rows"]}
    check("card: the services filled in; one row per field of the chosen services, travellers and phone",
          rows["services"]["value"] == "Train, Hotel" and list(rows) == ["services", "train_class", "train_time", "train_tatkal",
          "hotel_type", "hotel_rooms", "traveller:0", "traveller:1", "traveller:2", "phone"]
          and rows["train_class"]["current"] and card["now"] == "Now: train class", list(rows))
    r = say("2AC", CV)
    check("voice: later answers don't navigate", NAV not in r.ui_actions and r.ui_actions == [{"type": "refresh", "what": "booking"}])
    check("card: a voice answer fills its field", {r_["key"]: r_["value"] for r_ in wsd("booking:get", T2)["card"]["rows"]}["train_class"] == "2AC")
    v = ans(T2, "evening")
    check("card: a tap answer fills its field", {r_["key"]: r_["value"] for r_ in v["card"]["rows"]}["train_time"] == "Shaam")
    say("haan", CV)
    r = say("फ्री स्टार", CV)
    check("free star: 'फ्री स्टार' at the hotel type -> 3-star", BF.load(redis_conn, uid_a, T2).answers.get("hotel_type") == "3star"
          and r.reply_text.startswith("Kitne kamre"), r.reply_text)
    say("do", CV); say("Ramesh", CV)
    r = say("पच्चीस, पचहत्तर वर्ष", CV)
    check("two ages said -> 'Umar 75 hai? Sahi hai?' (nothing stored yet)", r.reply_text == "Umar 75 hai? Sahi hai?"
          and BF.load(redis_conn, uid_a, T2).travellers[0]["age"] is None, r.reply_text)
    r = say("nahi", CV)
    check("two ages: 'nahi' asks the age again", r.reply_text == "Ramesh ki umar?" and BF.load(redis_conn, uid_a, T2).travellers[0]["age"] is None)
    say("पच्चीस, पचहत्तर वर्ष", CV)
    r = say("haan", CV)
    check("two ages: 'haan' stores the last number", BF.load(redis_conn, uid_a, T2).travellers[0]["age"] == 75 and r.reply_text == "Yatri 2 ka naam?", r.reply_text)
    say("Priya", CV)
    r = say("tees, tees saal", CV)
    check("two ages: the same number twice is accepted", BF.load(redis_conn, uid_a, T2).travellers[1]["age"] == 30, r.reply_text)
    rows = {r_["key"]: r_["value"] for r_ in wsd("booking:get", T2)["card"]["rows"]}
    check("card: travellers as 'name, age saal', the next one '-'", rows["traveller:0"] == "Ramesh, 75 saal" and rows["traveller:1"] == "Priya, 30 saal"
          and rows["traveller:2"] == "-", rows)
    r = say("kuch aur baat", "conv_elsewhere")
    r = say("booking jaari rakho", "conv_elsewhere")
    check("voice resume: opens the screen again", NAV in r.ui_actions)
    rows2 = {r_["key"]: r_["value"] for r_ in wsd("booking:start", T2)["card"]["rows"]}
    check("leaving and coming back keeps every value on the card", rows2 == rows)
    check("free star only at the hotel type question", V.parse_choice("train_class", "free star") is None
          and V.parse_choice("hotel_type", "free star") == "3star" and V.parse_choice("flight_time", "free star") is None)
    BF.cancel(redis_conn, uid_a, T2)

    # ---- real test (fix): a name corrected by voice at the age question; "IndiGo" heard as "हिंदी को"
    redis_conn.delete(key(uid_a, T2))
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    state = lambda t=T2: BF.load(redis_conn, uid_a, t)  # noqa: E731
    say("flight book karwana hai", CV); say("subah", CV)
    r = say("हिंदी को चाहिए।", CV)
    check("airline: 'हिंदी को चाहिए।' (IndiGo misheard) -> IndiGo, next question", state().answers.get("flight_airline") == "IndiGo"
          and r.reply_text == "Ab yatriyon ke naam aur umar. Yatri 1 ka naam?", r.reply_text)
    say("Ramesh", CV); say("chalis", CV)
    r = say("संज्ह।", CV)
    check("evidence A: the misheard name is taken first", r.reply_text == "संज्ह ki umar?", r.reply_text)
    r = say("संज नहीं, नाम रोशन झा है।", CV)
    check("evidence A: 'संज नहीं, नाम रोशन झा है।' replaces the name and asks the age again",
          r.reply_text == "रोशन झा ki umar?" and state().travellers[1] == {"name": "रोशन झा", "age": None}, r.reply_text)
    r = say("संज नहीं, रोशन झा।", CV)
    check("evidence A: 'संज नहीं, रोशन झा।' at the age question: the name again, never an age",
          r.reply_text == "रोशन झा ki umar?" and state().travellers[1] == {"name": "रोशन झा", "age": None}, r.reply_text)
    r = say("पच्चीस साल।", CV)
    check("evidence A: then 'पच्चीस साल।' is the age of the corrected name", state().travellers[1] == {"name": "रोशन झा", "age": 25}
          and r.reply_text == "Bachche 1 ka naam?", r.reply_text)
    say("Aryan", CV)
    r = say("nahi", CV)
    check("bare 'nahi' at the age question -> 'Sahi naam boliye.', the name is asked again",
          r.reply_text == "Sahi naam boliye." and BF.current_question(state()) == "t2_name" and state().travellers[2]["name"] is None, r.reply_text)
    r = say("Arjun", CV)
    check("bare 'nahi': the next answer is the name", r.reply_text == "Arjun ki umar?" and state().travellers[2]["name"] == "Arjun", r.reply_text)
    r = say("galat hai", CV)
    check("bare 'galat hai' at the age question -> 'Sahi naam boliye.'", r.reply_text == "Sahi naam boliye.", r.reply_text)
    say("Arjun", CV)
    r = say("naam badlo", CV)
    check("'naam badlo' at the age question asks the name again", r.reply_text == "Bachche 1 ka naam?" and state().travellers[2]["name"] is None, r.reply_text)
    say("Arjun", CV)
    r = say("peeche", CV)
    check("'peeche' at the age question asks the name again", r.reply_text == "Bachche 1 ka naam?", r.reply_text)
    say("Arjun", CV)
    r = say("nahi, naam Aryan hai, umar aath saal", CV)
    check("Hinglish correction with the age too -> both stored, next question", state().travellers[2] == {"name": "Aryan", "age": 8}
          and r.reply_text.startswith("Ek mobile number"), r.reply_text)
    r = say("nahi, naam Rohan hai", CV)
    check("correction before the review (phone question): the last traveller's name, the age asked again",
          r.reply_text == "Rohan ki umar?" and state().travellers[2] == {"name": "Rohan", "age": None}, r.reply_text)
    r = say("aath", CV)
    check("... then back to the phone question", r.reply_text.startswith("Ek mobile number") and state().travellers[2]["age"] == 8, r.reply_text)
    r = say("yatri 1 ka naam galat hai, naam Mahesh hai", CV)
    check("'yatri 1 ka naam galat hai, naam Mahesh hai' at the phone question -> traveller 1", r.reply_text == "Mahesh ki umar?"
          and state().travellers[0] == {"name": "Mahesh", "age": None} and state().travellers[1]["name"] == "रोशन झा", r.reply_text)
    say("chalis", CV)
    r = say("nahi, naam ᱩᱢᱟᱱᱟᱛᱷ hai", CV)
    check("a correction in another script is refused like any name (nothing changed)",
          r.reply_text.startswith("Naam samajh nahi aaya") and state().travellers[2]["name"] == "Rohan", r.reply_text)
    say("9876543210", CV)
    r = say("haan", CV)
    check("review: the airline's normal name is spoken ('Flight subah, IndiGo.'), never the misheard words",
          r.reply_text.startswith("Flight subah, IndiGo.") and "हिंदी" not in r.reply_text, r.reply_text)
    g = wsd("booking:get", T2)
    check("review screen: 'Airline: IndiGo'", any("Airline: IndiGo" in x["text"] for x in g["summary"]), g.get("summary"))
    rows = {r_["key"]: r_["value"] for r_ in g["card"]["rows"]}
    check("card: corrected names shown", rows["traveller:0"] == "Mahesh, 40 saal" and rows["traveller:1"] == "रोशन झा, 25 saal", rows)
    BF.cancel(redis_conn, uid_a, T2)

    check("correction phrases (unit)", [ (V.name_fix(t, "age") or {}).get("name") for t in (
        "संज नहीं, रोशन झा", "नाम रोशन झा है", "nahi, naam Roshan Jha hai", "galat hai, Roshan Jha", "name is Roshan Jha")]
          == ["रोशन झा", "रोशन झा", "Roshan Jha", "Roshan Jha", "Roshan Jha"])
    check("not corrections: an age, 'nahi, 25', 'pata nahi'; at 'sahi hai?' a bare 'nahi'; later without 'naam'",
          V.name_fix("पच्चीस साल।", "age") is None and V.name_fix("nahi, 25", "age") is None and V.name_fix("pata nahi", "age") is None
          and V.name_fix("nahi", "confirm") is None and V.name_fix("nahi", "later") is None and V.name_fix("98765 43210", "later") is None)

    # ---- airline: known names and an unknown one (asked once before saving)
    check("airline aliases", [V.parse_choice("flight_airline", t) for t in ("IndiGo", "इंडिगो", "indigo airlines", "air india express",
          "एयर इंडिया", "spice jet", "akasa air", "alliance air", "star air", "fly ninety one", "IndiGo ya Air India")]
          == ["IndiGo", "IndiGo", "IndiGo", "Air India Express", "Air India", "SpiceJet", "Akasa Air", "Alliance Air", "Star Air", "Fly91", None])
    check("'हिंदी को' is IndiGo only at the airline question", V.parse_choice("flight_airline", "हिंदी को") == "IndiGo"
          and V.parse_choice("flight_time", "हिंदी को") is None)
    redis_conn.delete(key(uid_a, T1))
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    say("flight book karwana hai", CV, trip=TRIP1); say("raat", CV, trip=TRIP1)
    r = say("Vistara", CV, trip=TRIP1)
    check("unknown airline: 'Vistara airline? Sahi hai?' (nothing saved yet)", r.reply_text == "Vistara airline? Sahi hai?"
          and "flight_airline" not in state(T1).answers, r.reply_text)
    r = say("nahi", CV, trip=TRIP1)
    check("unknown airline: 'nahi' asks again", r.reply_text == "Koi khaas airline, ya jo sasta mile?" and "flight_airline" not in state(T1).answers, r.reply_text)
    say("Vistara", CV, trip=TRIP1)
    r = say("nahi, IndiGo", CV, trip=TRIP1)
    check("unknown airline: 'nahi, IndiGo' takes IndiGo", state(T1).answers.get("flight_airline") == "IndiGo", r.reply_text)
    BF.back(redis_conn, uid_a, T1)
    say("Vistara", CV, trip=TRIP1)
    r = say("haan", CV, trip=TRIP1)
    check("unknown airline: 'haan' keeps it", state(T1).answers.get("flight_airline") == "Vistara"
          and r.reply_text.startswith("Ab yatriyon ke naam aur umar."), r.reply_text)
    BF.back(redis_conn, uid_a, T1)
    say("Vistara", CV, trip=TRIP1)
    r = say("jo sasta mile", CV, trip=TRIP1)
    check("unknown airline: another answer instead of haan/nahi is taken as the answer", state(T1).answers.get("flight_airline") == "cheapest", r.reply_text)
    BF.back(redis_conn, uid_a, T1)
    v = ans(T1, "indigo")
    check("screen: typed 'indigo' is stored as 'IndiGo'", state(T1).answers.get("flight_airline") == "IndiGo", v.get("error"))
    BF.back(redis_conn, uid_a, T1)
    v = ans(T1, "Vistara")
    check("screen: a typed unknown airline is kept as typed (no extra question on the screen)", state(T1).answers.get("flight_airline") == "Vistara")
    BF.cancel(redis_conn, uid_a, T1)

# ---------------- real test BR-1004: the STT hint heard as an answer; names with lead-ins and repeats
from types import SimpleNamespace  # noqa: E402
from voice import pipeline, stt  # noqa: E402

HINT = "Namaste. Mujhe Delhi se Jaipur jaana hai, 3 din ke liye, budget 20 hazaar. Itinerary dikhao."
with mock.patch.object(openai_client, "chat_tools", fake):
    redis_conn.delete(key(uid_a, T1))
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    say("flight book karwana hai", CV, trip=TRIP1)
    close_requests()
    tr = SimpleNamespace(text=HINT, language="hi")
    n = len(FakeTools.calls)
    pipeline.decide_reply(SimpleNamespace(user_id=uid_a, conversation_id=CV, session_id=CV, screen="/trip/booking", trip=TRIP1,
                                          location=None, screen_place=None, turn_id="t_echo"), tr)
    st = BF.load(redis_conn, uid_a, T1)
    check("evidence A: the STT hint text at 'Flight kis time' -> 'nothing heard', no time set, no model call",
          tr.reply_text == pipeline.EMPTY_TRANSCRIPT_REPLY and tr.action == "unclear" and "flight_time" not in st.answers
          and BF.current_question(st) == "flight_time" and len(FakeTools.calls) == n, (tr.reply_text, st.answers))
    check("hint check: the hint, the hint inside a longer clip, most of the hint -> echo; normal answers are not",
          stt.is_prompt_echo(HINT) and stt.is_prompt_echo(HINT + " dopahar") and stt.is_prompt_echo("mujhe delhi se jaipur jaana hai 3 din ke liye budget 20 hazaar")
          and not any(stt.is_prompt_echo(t) for t in ("dopahar", "Mujhe Delhi se Jaipur jaana hai", "mujhe delhi se jaipur jaana hai 3 din ke liye", "")))
    with mock.patch.dict(os.environ, {"VOICE_STT_PROMPT": "Goa trip, Panaji, Calangute beach, do raat"}):
        check("hint check follows VOICE_STT_PROMPT (whatever hint is in use)", stt.is_prompt_echo("Goa trip, Panaji, Calangute beach, do raat")
              and not stt.is_prompt_echo(HINT))
    with mock.patch.dict(os.environ, {"VOICE_STT_PROMPT": ""}):
        check("no hint configured -> nothing is an echo", not stt.is_prompt_echo(HINT))
    r = say("3 din ke liye", CV, trip=TRIP1)
    check("'3 din ke liye' is not a flight time ('din' removed; digits)", "flight_time" not in BF.load(redis_conn, uid_a, T1).answers, r.reply_text)
    for said, want in (("dopahar", "afternoon"), ("दोपहर", "afternoon"), ("subah", "morning"), ("afternoon", "afternoon")):
        check(f"time: {said!r} -> {want}", V.parse_choice("flight_time", said) == want and V.parse_choice("train_time", said) == want)
    check("time: a long sentence / two time words / digits -> not taken", [V.parse_choice("flight_time", t) for t in (
        HINT, "mujhe lagta hai ki subah wali flight theek rahegi shayad", "subah ya shaam", "raat 9 baje", "din mein")] == [None] * 5)
    r = say("dopahar", CV, trip=TRIP1)
    check("... and 'dopahar' then answers it", BF.load(redis_conn, uid_a, T1).answers.get("flight_time") == "afternoon", r.reply_text)
    BF.cancel(redis_conn, uid_a, T1)

    # names (the exact BR-1004 transcripts), at the name step, at the age step and at the age "sahi hai?" step
    redis_conn.delete(key(uid_a, T1))
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    say("hotel book karwana hai", CV, trip=TRIP1); say("budget", CV, trip=TRIP1)
    r = say("ek kamra", CV, trip=TRIP1)
    check("names: at 'Yatri 1 ka naam?'", r.reply_text.endswith("Yatri 1 ka naam?"), r.reply_text)
    r = say("रात्रि एक का नाम रौशन", CV, trip=TRIP1)
    t0 = BF.load(redis_conn, uid_a, T1).travellers[0]
    check("B1: 'रात्रि एक का नाम रौशन' -> name रौशन, 'एक' is not an age", t0 == {"name": "रौशन", "age": None} and r.reply_text == "रौशन ki umar?",
          (t0, r.reply_text))
    for said in ("रात्री का नाम रोशन है, रात्रि रोशन है, रोशन है", "नाम है रोशन, सिर्फ रोशन", "भाई, नाम है रोशन", "रोशन नाम है उसका"):
        r = say(said, CV, trip=TRIP1)
        t0 = BF.load(redis_conn, uid_a, T1).travellers[0]
        check(f"B at the age question: {said!r} -> name रोशन, age still asked", t0 == {"name": "रोशन", "age": None}
              and r.reply_text == "रोशन ki umar?", (t0, r.reply_text))
    r = say("पच्चीस hours", CV, trip=TRIP1)
    check("the age question still reads 'पच्चीस hours' as 25", BF.load(redis_conn, uid_a, T1).travellers[0] == {"name": "रोशन", "age": 25},
          r.reply_text)
    BF.cancel(redis_conn, uid_a, T1)
    for said, want in (("रात्रि एक का नाम रौशन", "रौशन"), ("रात्री का नाम रोशन है, रात्रि रोशन है, रोशन है", "रोशन"),
                       ("नाम है रोशन, सिर्फ रोशन", "रोशन"), ("भाई, नाम है रोशन", "रोशन"), ("रोशन नाम है उसका", "रोशन"),
                       ("Roshan Jha", "Roshan Jha"), ("रोशन झा", "रोशन झा"), ("Mera naam Rahul Sharma hai", "Rahul Sharma"),
                       ("my name is Asha", "Asha"), ("Yatri 2 ka naam Priya hai, umar 30", "Priya")):
        name, age, _ = V.name_and_age(said)
        check(f"name step: {said!r} -> {want!r}", name == want and age in (None, 30) and (age == 30) == said.endswith("30"), (name, age))
    check("name step: 'Rahul, 34 saal' keeps its age", V.name_and_age("Rahul, 34 saal")[:2] == ("Rahul", 34))
    check("age 'sahi hai?' step: 'रात्रि एक का नाम रौशन' is a correction to रौशन (no age 1)",
          V.name_fix("रात्रि एक का नाम रौशन", "confirm") == {"name": "रौशन", "age": None, "who": None, "ask": None})
    check("nothing usable left -> 'Sahi naam boliye.' path", V.name_fix("naam hai", "age") == {"name": None, "age": None, "who": None, "ask": "name"}
          and V.name_and_age("bhai sirf")[0] is None)

# ---------------- real test BR-1005: "India" for Air India, edits at the review, "उमर" as the age word
import booking_mail  # noqa: E402
from models_booking import BookingRequestModel  # noqa: E402

TRIP3 = agent.TripInfo(title="Goa", start_date=d(5), end_date=d(7), id=T3)
with mock.patch.object(openai_client, "chat_tools", fake):
    st3 = lambda: BF.load(redis_conn, uid_a, T3)  # noqa: E731
    s3 = lambda text: say(text, CV, trip=TRIP3)   # noqa: E731

    def to_review(airline_said="India"):
        """flight + hotel, two adults, up to the review (the BR-1005 answers)."""
        redis_conn.delete(key(uid_a, T3))
        s3("flight aur hotel book karwana hai"); s3("raat")
        r_ = s3(airline_said)
        if r_.reply_text.endswith("Sahi hai?"):
            s3("हाँ।")
        s3("3 star"); s3("do kamre")
        s3("Roshan, 30 saal")
        r_ = s3("रोहन, उमर बाईस साल।")
        check("C: 'रोहन, उमर बाईस साल।' -> name रोहन, age 22 (उमर is the age word)", st3().travellers[1] == {"name": "रोहन", "age": 22}
              and r_.reply_text.startswith("Ek mobile number"), (st3().travellers[1], r_.reply_text))
        s3("9876543210")
        return s3("haan")

    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    r = to_review("India")
    check("A: 'India' at the airline question -> Air India (no 'India airline? Sahi hai?')",
          st3().answers.get("flight_airline") == "Air India", st3().answers)
    check("A: the spoken review says 'Air India'", r.reply_text.startswith("Flight raat, Air India. Hotel 3-star, do kamre. Do yatri.")
          and r.reply_text.endswith("Sahi hai?"), r.reply_text)
    for said, want in (("India", "Air India"), ("इंडिया", "Air India"), ("एयर इंडिया", "Air India"), ("air india", "Air India"),
                       ("airindia", "Air India"), ("इंडिया।", "Air India"), ("Air India Express", "Air India Express"),
                       ("एयर इंडिया एक्सप्रेस", "Air India Express"), ("इंडिया एक्सप्रेस", "Air India Express"),
                       ("Vistara", V.AIRLINE_CHECK + "Vistara")):
        check(f"A: airline question {said!r} -> {want!r}", V.parse_choice("flight_airline", said) == want, V.parse_choice("flight_airline", said))
    check("A: 'India' is Air India only at the airline question", V.parse_choice("flight_time", "India") is None
          and BF.airline_name("India") is None)

    # B: the exact sentences at the review
    before = st3()
    r = s3("मैंने बोला था एयरलाइन का नाम एयर इंडिया, एयर इंडिया।")
    after = st3()
    check("B1: 'एयरलाइन का नाम एयर इंडिया' at the review changes only the airline, travellers and the rest kept, review again",
          after.answers == before.answers and after.travellers == before.travellers and after.phone == before.phone and after.phone_ok
          and BF.current_question(after) == "review" and r.reply_text.startswith("Flight raat, Air India.")
          and "naam" not in r.reply_text.lower(), r.reply_text)
    r = s3("ये सब तो मैंने बता ही दिया था। मुझे बस एयर इंडिया चेंज करना था, बाकी सब चीज तो सेम ही है।")
    after = st3()
    check("B2: the second sentence never becomes a name; travellers kept, still at the review",
          after.travellers == before.travellers and BF.current_question(after) == "review"
          and "akshar" not in r.reply_text and "Yatri 1" not in r.reply_text, r.reply_text)
    BF.cancel(redis_conn, uid_a, T3)

    # the review with "India" first saved as an unknown airline (the BR-1005 case): the airline sentence fixes it
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    redis_conn.delete(key(uid_a, T3))
    to_review("Indus")
    before = st3()
    r = s3("मैंने बोला था एयरलाइन का नाम एयर इंडिया, एयर इंडिया।")
    check("B1 from a wrong airline: the airline becomes Air India, nothing else changes",
          st3().answers == {**before.answers, "flight_airline": "Air India"} and st3().travellers == before.travellers
          and r.reply_text.startswith("Flight raat, Air India."), (st3().answers, r.reply_text))
    r = s3("airline badlo")
    check("review edit without a value: only the airline question, then back to the review",
          r.reply_text == "Koi khaas airline, ya jo sasta mile?" and "flight_airline" not in st3().answers
          and st3().answers.get("hotel_type") == "3star", r.reply_text)
    r = s3("IndiGo")
    check("... the new airline, then the review read again", st3().answers.get("flight_airline") == "IndiGo"
          and r.reply_text.startswith("Flight raat, IndiGo.") and st3().travellers == before.travellers, r.reply_text)
    r = s3("hotel 4 star")
    check("review: 'hotel 4 star' applied directly, review again", st3().answers.get("hotel_type") == "4plus"
          and st3().answers.get("hotel_rooms") == 2 and r.reply_text.startswith("Flight raat, IndiGo. Hotel 4-star"), r.reply_text)
    r = s3("hotel badalna hai")
    check("review: 'hotel badalna hai' asks only the hotel type", r.reply_text.startswith("Hotel kaisa chahiye")
          and st3().answers.get("hotel_rooms") == 2, r.reply_text)
    r = s3("budget")
    check("... then the review again (rooms kept)", BF.current_question(st3()) == "review" and "do kamre" in r.reply_text, r.reply_text)
    r = s3("kamre teen kar do")
    check("review: 'kamre teen kar do' -> 3 rooms ('kar do' is not 2)", st3().answers.get("hotel_rooms") == 3
          and "teen kamre" in r.reply_text, r.reply_text)
    r = s3("kamre badal do")
    check("review: 'kamre badal do' asks only the rooms", r.reply_text.startswith("Kitne kamre") and "hotel_rooms" not in st3().answers
          and st3().answers.get("hotel_type") == "budget", r.reply_text)
    s3("do")
    r = s3("flight subah ki kar do")
    check("review: 'flight subah ki kar do' -> the flight time only", st3().answers.get("flight_time") == "morning"
          and st3().answers.get("flight_airline") == "IndiGo" and r.reply_text.startswith("Flight subah, IndiGo."), r.reply_text)
    r = s3("phone number badlo")
    check("review: 'phone number badlo' asks only the phone", r.reply_text.startswith("Ek mobile number") and st3().phone is None
          and st3().travellers == before.travellers, r.reply_text)
    r = s3("9123456789")
    check("... read back as usual", r.reply_text == "Number: 9 1 2 3 4, 5 6 7 8 9. Sahi hai?", r.reply_text)
    r = s3("haan")
    check("... then the review again", BF.current_question(st3()) == "review" and "Phone 91234 56789" in r.reply_text, r.reply_text)
    r = s3("phone number 98765 43210 kar do")
    check("review: 'phone number 98765 43210 kar do' -> the new number read back", st3().phone == "9876543210"
          and r.reply_text == "Number: 9 8 7 6 5, 4 3 2 1 0. Sahi hai?", r.reply_text)
    s3("haan")
    r = s3("yatri 2 ka naam badlo")
    check("review: 'yatri 2 ka naam badlo' -> only traveller 2 asked again", st3().travellers[0] == before.travellers[0]
          and st3().travellers[1] == {"name": None, "age": None} and r.reply_text == "Yatri 2 ka naam?", (st3().travellers, r.reply_text))
    s3("Mohan, 40 saal")
    check("... then the review again", BF.current_question(st3()) == "review" and st3().travellers[1] == {"name": "Mohan", "age": 40})
    r = s3("yatriyon ke naam badlo")
    check("review: 'yatriyon ke naam badlo' -> the travellers again", r.reply_text.endswith("Yatri 1 ka naam?")
          and st3().travellers == [{"name": None, "age": None}] * 2 and st3().answers.get("flight_airline") == "IndiGo", r.reply_text)
    s3("Roshan, 30 saal"); s3("रोहन, उमर बाईस साल।")
    check("... back at the review with everything else kept", BF.current_question(st3()) == "review" and st3().phone == "9876543210")
    before = st3()
    for said in ("naam", "mera naam", "ye sab to maine bata diya tha", "kuch samajh nahi aa raha hai bhai", "Rohan Sharma"):
        r = s3(said)
        after = st3()
        check(f"review: unrecognised {said!r} -> 'Samajh nahi aaya.' + the review; nothing cleared",
              r.reply_text.startswith("Samajh nahi aaya.") and "Flight subah, IndiGo." in r.reply_text
              and after.travellers == before.travellers and after.answers == before.answers and after.phone == before.phone
              and BF.current_question(after) == "review", r.reply_text)
    s3("IndiGo theek hai")
    check("review: 'IndiGo theek hai' (the same airline + yes) is the review's yes: saved", st3() is None)
    close_requests()

    # the review's yes after 'India': the request and the partner email say "Air India"
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    to_review("इंडिया")
    r = s3("haan")
    with database.SessionLocal() as db:
        row = db.query(BookingRequestModel).filter(BookingRequestModel.trip_id == T3).order_by(BookingRequestModel.created_at.desc()).first()
        body = booking_mail.build_message(booking_mail._row_dict(row), booking_mail._trip_info(db, T3), "a@example.com",
                                          "b@example.com").get_content()
    check("A: saved request + email: 'Airline: Air India' (never 'India'), 'रोहन, 22 years'",
          row.preferences.get("flight_airline") == "Air India" and "Airline: Air India\n" in body and "Airline: India" not in body
          and "रोहन, 22 years" in body and "उमर" not in body, body)
    close_requests()

    # "Umar" is also a name: umar / उमर / age is an age label only with a number next to it
    for said, want in (("रोहन, उमर बाईस साल", ("रोहन", 22)), ("रोहन उम्र 22", ("रोहन", 22)), ("Umar Farooq", ("Umar Farooq", None)),
                       ("उमर फारूक", ("उमर फारूक", None)), ("Umar, age 30", ("Umar", 30)), ("मेरा नाम उमर है", ("उमर", None)),
                       ("Umar", ("Umar", None)), ("बाईस साल उमर रोहन", ("रोहन", 22)), ("Rohan umar twenty two", ("Rohan", 22))):
        got = V.name_and_age(said)
        check(f"age word: {said!r} -> {want}", got == (*want, False), got)
    CV = f"conv_bk_{uuid.uuid4().hex[:6]}"
    redis_conn.delete(key(uid_a, T3))
    s3("hotel book karwana hai"); s3("budget"); s3("ek kamra")
    r = s3("Umar Farooq")
    check("flow: 'Umar Farooq' -> name 'Umar Farooq', the age asked next", st3().travellers[0] == {"name": "Umar Farooq", "age": None}
          and r.reply_text == "Umar Farooq ki umar?", r.reply_text)
    BF.cancel(redis_conn, uid_a, T3)

logs = log_buf.getvalue()
check("logs: [BOOKING FLOW] lines with flags", "[BOOKING FLOW] event=answer" in logs and "skipped=true" in logs)
leaks = [w for w in ("Rahul", "Priya", "Aryan", "Asha", "Roshan", "रोशन", "रौशन", "Jaipur", "hazaar", "संज", "Mahesh", "Rohan", "Vistara", "हिंदी", "राहुल", "रोहन", "Mohan", "उमर", "Farooq", "इंडिया", "98765", "9876543210", "91234", "chautees", "Sharma") if w in logs]
check("logs: no names, numbers or words", not leaks, leaks)
check("database: nothing but booking_requests changed by the whole booking flow", db_snapshot() == BEFORE)
check("redis: no booking keys left for these users", not list(redis_conn.scan_iter(f"booking:flow:{uid_a}:*"))
      and not list(redis_conn.scan_iter(f"booking:flow:{uid_b}:*")))

client.__exit__(None, None, None)
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
