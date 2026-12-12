"""
The five LiveKit fixes for Save My Day: the code trigger, the short spoken preview, short yes / no answers, the
language lock and relative times. The worker's own part (which sounds it sends) is in
livekit_voice/test_short_answers.py.
Run from backend/: python -m tests.test_voice_day_fixes
No network, no real DB / Redis / AI; "now" is fixed.
"""
import os
import re
import sys
import uuid
from datetime import datetime, timedelta, timezone

os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
os.environ["VOICE_TTS_ENABLED"] = "false"
os.environ.pop("VOICE_SAVE_MY_DAY", None)

import tests.voice_route_harness as H  # noqa: E402  first: patches dotenv, the DB, Redis and the model

import database  # noqa: E402
import models_package  # noqa: E402,F401
import payment_models  # noqa: E402,F401
import day_replan as DR  # noqa: E402
import openai_client  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from livekit_voice import turn_hints as TH  # noqa: E402
from voice import agent, day_signals as DS, pending as P  # noqa: E402
from voice.tools import save_day as SD  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


R = H.fake_redis
USER = "usr_dayfix"
IST = timezone(timedelta(hours=5, minutes=30))
TODAY, TOMORROW = "2026-12-10", "2026-12-11"
SD.now_ist = lambda: datetime(2026, 12, 10, 14, 0, tzinfo=IST)
STATION, HOTEL, GHAT = (25.327, 82.986), (25.300, 83.005), (25.3065, 83.0103)

SD.find_place = lambda q: ({"name": "Dashashwamedh Ghat", "latitude": GHAT[0], "longitude": GHAT[1], "place_id": "g"}
                           if "aarti" in q.lower() else
                           {"name": "Varanasi Junction", "latitude": STATION[0], "longitude": STATION[1], "place_id": "s"}
                           if "station" in q.lower() else None)
SD.route_function = lambda user_id: (lambda a, b, mode: (int(DR.metres(a, b) * 1.2 // (70 if mode == "walk" else 250)) + 1,
                                                         DR.metres(a, b) * 1.2))
SD.place_hours = lambda place_id: None

CHOICE = []
_chat = openai_client.chat_tools


def capture(messages, tools, **kw):
    CHOICE.append(kw.get("tool_choice"))
    return _chat(messages, tools, **kw)


openai_client.chat_tools = capture


def llm(tool=None, args=None, text="Theek hai."):
    H.LLM["calls"] = 0
    CHOICE.clear()
    H.LLM["fn"] = (lambda m: {"content": None, "tool_calls": [{"name": tool, "arguments": dict(args or {})}]}) if tool \
        else (lambda m: {"content": text, "tool_calls": []})


def forced():
    return bool(CHOICE) and isinstance(CHOICE[0], dict) and CHOICE[0]["function"]["name"] == "replan_today"


def seed():
    tid, iid, now = f"trip_{uuid.uuid4().hex[:8]}", f"it_{uuid.uuid4().hex[:8]}", "2026-12-01T00:00:00Z"
    rows = [("Kashi Vishwanath Temple darshan and old city walk", "01:00 PM", "SIGHTSEEING", (25.3109, 83.0107)),
            ("Kashi Chat Bhandar", "02:00 PM", "DINING", (25.3075, 83.009)),
            ("Hotel Ganges View check-in", "03:00 PM", "RELAXATION", HOTEL),
            ("Sarnath Museum and Dhamek Stupa", "04:00 PM", "SIGHTSEEING", (25.381, 83.024)),
            ("Ganga Aarti at Dashashwamedh Ghat", "06:45 PM", "SIGHTSEEING", GHAT)]
    with database.SessionLocal() as db:
        db.add(TripModel(id=tid, user_id=USER, title="Varanasi trip", status="PLANNING", start_date=TODAY,
                         end_date=TOMORROW, total_days=2, destination={"name": "Varanasi"}, travelers=[], budget={},
                         created_at=now, updated_at=now))
        db.add(ItineraryModel(id=iid, trip_id=tid, created_at=now, updated_at=now))
        did = f"day_{uuid.uuid4().hex[:8]}"
        db.add(ItineraryDayModel(id=did, itinerary_id=iid, day_number=1, date=TODAY, title="Day 1"))
        for title, slot, kind, point in rows:
            db.add(ItineraryActivityModel(id=f"act_{uuid.uuid4().hex[:10]}", day_id=did, time_slot=slot, title=title,
                                          activity_type=kind, latitude=point[0], longitude=point[1]))
        db.commit()
    return agent.TripInfo(title="Varanasi trip", start_date=TODAY, end_date=TOMORROW, id=tid)


def turn(text, conv, trip, **kw):
    return agent.run_agent(text, "hi", user_id=USER, conversation_id=conv, screen="/trip", trip=trip, redis_conn=R, **kw)


def conv():
    return f"conv_df_{uuid.uuid4().hex[:8]}"


TRIP = seed()
LATE = {
    "the log's sentence": "Main raat ki jo pooja hoti hai uski activity nahi miss, aarti miss nahi karna chahta",
    "the late-train sentence": "Meri train do ghante late hai, aarti miss nahi karni, ab kya karein?",
    "'train late hai'": "train late hai",
    "English": "My train is delayed and I don't want to miss the aarti",
    "Bengali": "আমার ট্রেন দেরি করছে, আরতি মিস করতে চাই না",
    "Hindi script": "ट्रेन लेट है",
}
NOT_OURS = ("kal baarish hogi?", "aaj ka mausam kaisa hai", "temperature kitna hai", "lunch ki jagah koi aur do",
            "swap karo", "aaj ka route optimize karo", "kitni der lagegi", "late night khana kahan milega")

print("== 1. the trigger")
check("flag off: nothing is forced", not any(SD.must_replan(t, TRIP, R, USER, conv()) for t in LATE.values()))
llm("get_weather", {})
turn("train late hai", conv(), TRIP)
check("flag off: tool_choice stays auto", CHOICE == ["auto"], CHOICE)

os.environ["VOICE_SAVE_MY_DAY"] = "true"
for label, text in LATE.items():
    llm("get_weather", {})            # whatever the model would choose
    r = turn(text, conv(), TRIP)
    check(f"{label}: replan_today forced", forced() and r.action.startswith("smart"), (CHOICE, r.action, r.reply_text))
for text in NOT_OURS:
    check(f"not ours: {text!r}", not SD.must_replan(text, TRIP, R, USER, conv()))
llm(text="Dekhta hoon.")
turn("aaj baarish ki wajah se mausam kharab hai", conv(), TRIP)
check("a weather sentence goes to the model with tool_choice auto", CHOICE == ["auto"], CHOICE)
check("no trip open: not forced", not SD.must_replan("train late hai", None, R, USER, conv()))
later = agent.TripInfo(title="Later", start_date="2027-02-01", end_date="2027-02-03", id=TRIP.id)
check("today outside the trip: not forced", not SD.must_replan("train late hai", later, R, USER, conv()))

print("\n== 1b. a waiting question keeps the turn")
c = conv()
llm("replan_today", {"arrival_place": "station", "event_name": "aarti"})
r = turn("train late hai", c, TRIP)
check("it asks the arrival time", "kitne baje" in r.reply_text, r.reply_text)
for text in ("pata nahi abhi dekhna padega", "Explore kholo", "haan", "Goa ka trip banao"):
    llm("navigate", {"page": "explore"})
    r = turn(text, c, TRIP)
    check(f"{text!r}: no other tool, the question is asked again",
          not r.ui_actions and "kitne baje" in r.reply_text and (SD.load_state(R, USER, c) or {}).get("asking") == "arrival",
          (r.action, r.reply_text, r.ui_actions))
llm("get_weather", {})
turn("mausam kaisa hai", c, TRIP)
check("a weather question still goes to the model freely, and the question stays",
      CHOICE == ["auto"] and (SD.load_state(R, USER, c) or {}).get("asking") == "arrival", CHOICE)
llm("navigate", {"page": "explore"})
r = turn("Kareeb do ghante baad", c, TRIP)
check("'Kareeb do ghante baad' is the arrival time (no model call, 4 PM)", H.LLM["calls"] == 0 and r.pending_confirmation
      and "pahunchne" not in r.reply_text, (r.reply_text, H.LLM["calls"]))

print("\n== 2. the spoken preview")
card = r.pending_confirmation["summary"]
sentences = [s for s in re.split(r"(?<=[.?!।])\s+", r.reply_text.strip()) if s]
check("at most 4 sentences", len(sentences) <= 4, sentences)
check("under about 250 characters", len(r.reply_text) <= 250, (len(r.reply_text), r.reply_text))
check("says what changes / is skipped, when to leave, and asks",
      ("badlenge" in r.reply_text or "Chhodenge" in r.reply_text) and "niklein" in r.reply_text
      and r.reply_text.endswith("Apply karun?"), r.reply_text)
check("one short uncertainty note", r.reply_text.count("andaaza") == 1, r.reply_text)
check("the full detail is on the Confirm card, line by line, with its own title",
      len(card) > len(r.reply_text) and "\n" in card and "andaaza" in card
      and r.pending_confirmation.get("title") == "Update today's plan?" and P.get(R, USER, c)["summary"] == card, card)
r = turn("Ha, apply karo", c, TRIP)
check("'Ha, apply karo' applies it (no model call)", r.action == "smart_applied", (r.action, r.reply_text))
for text, yes in (("Maine bola haan", True), ("haan apply kar do", True), ("apply mat karo", False), ("nahi", False),
                  ("apply karne se pehle batao hotel kab", False)):
    check(f"{text!r} {'is' if yes else 'is not'} a yes", SD.says_yes(text) is yes)

print("\n== 5. times from now (14:00)")
for text, minutes in (("do ghante baad", 120), ("kareeb do ghante baad", 120), ("ek ghante mein", 60),
                      ("aadhe ghante baad", 30), ("45 minute baad", 45), ("in two hours", 120), ("after half an hour", 30),
                      ("दो घंटे बाद", 120), ("करीब आधे घंटे में", 30), ("४५ मिनट बाद", 45), ("एक घंटे में", 60),
                      ("দুই ঘণ্টা পরে", 120), ("আধ ঘণ্টা পর", 30), ("৪৫ মিনিট পরে", 45), ("এক ঘণ্টার মধ্যে", 60)):
    got = SD._time_answer(text, 14 * 60)
    check(f"{text!r} -> {14 * 60 + minutes}", got == 14 * 60 + minutes, got)
for text, want in (("6 baje", 1080), ("shaam 7 baje", 1140), ("6:30", 1110), ("18:45", 1125)):
    check(f"absolute unchanged: {text!r}", SD._time_answer(text, 14 * 60) == want, SD._time_answer(text, 14 * 60))
check("'2 ghante late' and 'do ghante pehle' are not times from now",
      DS.relative_minutes("2 ghante late") is None and DS.relative_minutes("do ghante pehle") is None)
check("past midnight: no time", SD._time_answer("12 ghante baad", 14 * 60) is None)
got = SD.clean_args({"arrival_time": "03:00", "event_time": "05:00"}, "do ghante baad pahunchenge, aarti miss nahi karni")
check("in the first sentence too: code adds to now, the model's guesses are dropped",
      got.get("arrival") == 960 and "event_time" not in got, got)

print("\n== 3. short answers (backend)")
with TestClient(H.app) as client:
    trips = [TRIP]

    def post(c, text, **kw):
        body = H.turn_body(user_id=USER, conversation_id=c, text=text, trip_id=trips[-1].id, **kw)
        return H.post_turn(client, body).json()

    c = conv()
    trips.append(seed())
    llm("replan_today", {"arrival_time": "16:00", "arrival_place": "station", "event_name": "aarti"})
    out = post(c, "4 baje station pahunchenge, aarti miss nahi karni", audio_ms=3000)
    check("after 'Apply karun?' the brain says a yes / no is expected", out.get("expects_yes_no") is True, out)
    out = post(c, "hmm theek", short_answer=True, audio_ms=800)
    check("a short answer with a yes word is taken", not out.get("ignored"), out)
    c = conv()
    trips.append(seed())
    llm("replan_today", {"arrival_time": "16:00", "arrival_place": "station", "event_name": "aarti"})
    post(c, "4 baje station pahunchenge, aarti miss nahi karni", audio_ms=3000)
    llm(text="x")
    out = post(c, "chai", short_answer=True, audio_ms=800)
    check("a short sound that is no answer is ignored (no model call, the question stays)",
          out == {"ok": True, "ignored": True} and H.LLM["calls"] == 0 and P.get(R, USER, c) is not None, out)
    out = post(c, "haan", short_answer=True, audio_ms=800)
    check("a 0.3 s 'haan' applies while the question is open", out["reply"]["action"] == "smart_applied", out)
    check("... and nothing is expected after it", out.get("expects_yes_no") is False, out)
    out = post(conv(), "haan", short_answer=True, audio_ms=800)
    check("with nothing pending a short 'haan' is dropped", out == {"ok": True, "ignored": True}, out)

    print("\n== 4. the language lock")
    c = conv()
    llm(text="Theek hai.")
    out = post(c, "mujhe aaj ka poora plan batao zara", language="hi-IN", audio_ms=2600)
    check("a full sentence sets hi-IN", out.get("session_language") == "hi-IN", out)
    out = post(c, "Ha, apply karo", language="gu-IN", audio_ms=900)
    check("'Ha, apply karo' tagged gu-IN keeps hi-IN, spoken in hi-IN",
          out.get("session_language") == "hi-IN" and out.get("tts_language") == "hi-IN", out)
    llm(text="ok")
    out = post(c, "okay", language="en-IN", audio_ms=700)
    check("a short English-tagged 'okay' does not switch either", out.get("session_language") == "hi-IN", out)
    c2 = conv()
    post(c2, "mujhe aaj ka poora plan batao zara", language="hi-IN", audio_ms=2600)
    R.delete(f"voice:mem:{USER}:{c2}")
    out = post(c2, "okay thank you", language="en-IN", audio_ms=800)
    check("the reply's own words follow the held language", out["reply"]["reply_text"] == agent.ACK_REPLY["hi"], out["reply"])
    out = post(conv(), "okay thank you", language="en-IN", audio_ms=800)
    check("... with no language held, English as before", out["reply"]["reply_text"] == agent.ACK_REPLY["en"], out["reply"])
    out = post(c, "તમે મને આજનો પ્લાન કહો ને", language="gu-IN", audio_ms=2400)
    check("a clear Gujarati sentence switches", out.get("session_language") == "gu-IN", out)
    check("4+ words with a tag switch (Roman script)",
          TH.lock_language(R, USER, c, "en-IN", "please tell me the plan for today", 2500)[0] == "en-IN")
    check("another script switches even when short", TH.lock_language(R, USER, c, "bn-IN", "হ্যাঁ", 600)[0] == "bn-IN")
    R.setex(TH._key(USER, c), 100, "hi-IN")
    check("under 1.5 s never switches on the tag", TH.lock_language(R, USER, c, "gu-IN", "ha ha ha ha ha", 1200)[0] == "hi-IN")

    os.environ.pop("VOICE_SAVE_MY_DAY", None)
    llm(text="Theek hai.")
    out = post(conv(), "haan", language="gu-IN", audio_ms=700, short_answer=True)
    check("flag off: the response has only today's fields and nothing is ignored",
          set(out) == {"ok", "brain_ms", "pre_ms", "reply", "tts_language"}, sorted(out))

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
