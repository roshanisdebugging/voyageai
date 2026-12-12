"""
Save My Day (VOICE_SAVE_MY_DAY): day_replan.py, voice/tools/save_day.py and its wiring in voice/agent.py.
Run from backend/: python -m tests.test_voice_save_my_day
No network, no real DB / Redis / AI: the harness gives an in-memory SQLite and Redis and replaces the model; the place
search, travel times and opening hours are fakes.
"""
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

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
import open_places as OP  # noqa: E402
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from voice import agent, draft as D, pending as P  # noqa: E402
from voice.tools import actions as A, save_day as SD, smart  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


R = H.fake_redis
USER = "usr_saveday"
IST = timezone(timedelta(hours=5, minutes=30))
TODAY, TOMORROW = "2026-12-10", "2026-12-11"
NOW = {"at": datetime(2026, 12, 10, 14, 0, tzinfo=IST)}
SD.now_ist = lambda: NOW["at"]

STATION, HOTEL, GHAT = (25.327, 82.986), (25.300, 83.005), (25.3065, 83.0103)
SEARCHED, ROUTED = [], []


def fake_find_place(query):
    SEARCHED.append(query)
    q = query.lower()
    for key, name, point in (("railway station", "Varanasi Junction", STATION), ("aarti", "Dashashwamedh Ghat", GHAT),
                             ("assi", "Assi Ghat", (25.289, 83.007)), ("ganges view", "Hotel Ganges View", HOTEL)):
        if key in q:
            return {"name": name, "latitude": point[0], "longitude": point[1], "place_id": "ChIJ" + key.replace(" ", "")}
    return None


def fake_route(a, b, mode):
    ROUTED.append((a, b, mode))
    m = DR.metres(a, b) * 1.2
    return (int(m // 70) + 1, m) if mode == "walk" else (int(m // 250) + 5, m)


SD.find_place = fake_find_place
SD.route_function = lambda user_id: fake_route
SD.place_hours = lambda place_id: None

SENT = {"tools": None, "system": ""}


def llm(tool=None, args=None, text="Theek hai."):
    H.LLM["calls"] = 0
    H.LLM["fn"] = (lambda messages: {"content": None, "tool_calls": [{"name": tool, "arguments": dict(args or {})}]}) if tool \
        else (lambda messages: {"content": text, "tool_calls": []})


_fake_chat = openai_client.chat_tools


def capture_chat(messages, tools, **kw):
    SENT["tools"], SENT["system"] = tools, messages[0]["content"]
    return _fake_chat(messages, tools, **kw)


openai_client.chat_tools = capture_chat


# ---------------------------------------------------------------- data

def seed(extra=()):
    """A Varanasi trip, today and tomorrow. Returns (TripInfo, {name: activity_id})."""
    tid, iid = f"trip_{uuid.uuid4().hex[:8]}", f"it_{uuid.uuid4().hex[:8]}"
    ids = {}
    now = "2026-12-01T00:00:00Z"
    today_rows = [
        # key, title, slot, type, point, flags
        ("done", "Sunrise boat ride", "06:00 AM", "SIGHTSEEING", (25.289, 83.007), {"is_done": True}),
        ("lunch", "Kashi Chat Bhandar", "01:00 PM", "DINING", (25.3075, 83.009), {}),
        ("hotel", "Hotel Ganges View check-in", "03:00 PM", "RELAXATION", HOTEL, {}),
        ("sarnath", "Sarnath Museum", "04:00 PM", "SIGHTSEEING", (25.381, 83.024), {}),
        ("booked", "Booked silk weaving show", "09:30 PM", "SIGHTSEEING", (25.31, 83.0), {"booking_reference_id": "BK1"}),
    ] + list(extra)
    with database.SessionLocal() as db:
        db.add(TripModel(id=tid, user_id=USER, title="Varanasi trip", status="PLANNING", start_date=TODAY, end_date=TOMORROW,
                         total_days=2, destination={"name": "Varanasi", "latitude": 25.31, "longitude": 83.0},
                         travelers=[], budget={}, created_at=now, updated_at=now))
        db.add(ItineraryModel(id=iid, trip_id=tid, created_at=now, updated_at=now))
        for n, (date, acts) in enumerate(((TODAY, today_rows), (TOMORROW, [
                ("tomorrow", "Ramnagar Fort", "10:00 AM", "SIGHTSEEING", (25.27, 83.02), {})])), start=1):
            did = f"day_{uuid.uuid4().hex[:8]}"
            db.add(ItineraryDayModel(id=did, itinerary_id=iid, day_number=n, date=date, title=f"Day {n}"))
            for key, title, slot, kind, point, flags in acts:
                ids[key] = f"act_{uuid.uuid4().hex[:10]}"
                db.add(ItineraryActivityModel(id=ids[key], day_id=did, time_slot=slot, title=title, activity_type=kind,
                                              latitude=point[0] if point else None, longitude=point[1] if point else None,
                                              estimated_cost_inr=100, **flags))
        db.commit()
    return agent.TripInfo(title="Varanasi trip", start_date=TODAY, end_date=TOMORROW, id=tid), ids


def rows(ids):
    with database.SessionLocal() as db:
        out = {}
        for key, aid in ids.items():
            a = db.get(ItineraryActivityModel, aid)
            out[key] = None if a is None else (a.time_slot, a.title, bool(a.is_done))
        return out


def turn(text, conv, trip, *, lang="hi", location=None):
    return agent.run_agent(text, lang, user_id=USER, conversation_id=conv, screen="/trip", trip=trip, redis_conn=R,
                           location=location)


def new_conv():
    return f"conv_sd_{uuid.uuid4().hex[:8]}"


SCENARIO = "Train 90 minute late hai. Maa zyada chal nahi sakti. Hotel check-in karna hai aur aarti miss nahi karni. Ab kya karein?"
EXTRACTED = {"delay_minutes": 90, "low_walking": True, "hotel": True, "event_name": "Ganga aarti"}


def run_scenario(arrival_answer, event_answer="aarti 7 baje hai", trip=None, ids=None):
    if trip is None:
        trip, ids = seed()
    conv = new_conv()
    llm("replan_today", EXTRACTED)
    q1 = turn(SCENARIO, conv, trip)
    q2 = turn(arrival_answer, conv, trip)
    llm("replan_today", {"event_time": "19:00"})
    r = turn(event_answer, conv, trip)
    return trip, ids, conv, q1, q2, r


# ---------------------------------------------------------------- 1. the pure planner
print("== 1. day_replan: exact search, hard rules")
P0 = (25.300, 83.000)
near = lambda metres_north: (P0[0] + metres_north / 111000.0, P0[1])  # noqa: E731
event = DR.FixedEvent("Aarti", near(300), 19 * 60)
stops = [DR.Stop("hotel", "Hotel", near(100), "hotel"), DR.Stop("a", "Museum", near(200))]
p = DR.replan_day(stops, 15 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("everything fits: ok, hotel before the event, leave-by = event - buffer - travel",
      p.status == "ok" and [s.key for s in p.stops].index("hotel") < [s.key for s in p.stops].index("event")
      and p.leave_by == 19 * 60 - 15 - next(s for s in p.stops if s.key == "event").travel_min and not p.skipped, p)
check("unknowns are marked", {"route_estimate", "no_stairs_crowd_data", "event_time_unconfirmed", "hours_unknown"} <= set(p.uncertain), p.uncertain)
p = DR.replan_day(stops, 18 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("little time: optional sightseeing goes first, the hotel stays",
      [s.key for s in p.skipped] == ["a"] or all(s.key != "a" or s.start > 19 * 60 for s in p.stops), p)
closed = OP.OpenPlace(ref="P1", place_id="x", name="Museum", lat=0, lng=0, week=[[(600, 1020)] for _ in range(7)])
p = DR.replan_day([DR.Stop("a", "Museum", near(200), hours=closed)], 17 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("opening hours are hard: a place that is shut is skipped", [s.key for s in p.skipped] == ["a"], p)
p = DR.replan_day([DR.Stop("a", "Museum", near(200), hours=closed)], 8 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("... and one that opens later is waited for", next(s for s in p.stops if s.key == "a").start >= 600, p)
far = DR.Stop("far", "Far fort", near(5000))
p = DR.replan_day([far], 12 * 60, event, 600, fake_route, start_point=P0, date=TODAY)
check("walking limit: an optional stop beyond 600 m is dropped", [s.key for s in p.skipped] == ["far"], p)
p = DR.replan_day([far], 12 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("... without a limit it is driven to", not p.skipped and any(s.mode == "drive" for s in p.stops), p)
p = DR.replan_day([DR.Stop("hotel", "Hotel", near(5000), "hotel")], 12 * 60, event, 600, fake_route, start_point=P0, date=TODAY)
check("... the hotel and the event may be reached by vehicle", p.status == "ok" and p.stops[0].mode == "drive", p)
p = DR.replan_day([DR.Stop("a", "Museum", near(200))], 17 * 60 + 30, event, None, fake_route, start_point=P0, date=TODAY,
                  blocked=[(17 * 60, 18 * 60 + 30)])
check("a booked interval is never overlapped", all(s.key != "a" or s.start >= 19 * 60 for s in p.stops), p)
p = DR.replan_day(stops, 18 * 60 + 50, event, None, fake_route, start_point=P0, date=TODAY)
check("inside the buffer: fallback event_tight, straight to the event", p.status == "fallback" and p.reason == "event_tight"
      and p.stops[0].key == "event", p)
p = DR.replan_day(stops, 19 * 60 + 30, event, None, fake_route, start_point=P0, date=TODAY)
check("past the event: fallback event_missed", p.reason == "event_missed", p)
p = DR.replan_day(stops, 15 * 60, event, None, lambda a, b, m: None, start_point=P0, date=TODAY)
check("no route at all: impossible, never an invented time", p.status == "impossible" and p.reason == "no_route", p)
six = [DR.Stop(str(i), f"S{i}", near(50 * i)) for i in range(8)]
ROUTED.clear()
p = DR.replan_day(six, 8 * 60, event, None, fake_route, start_point=P0, date=TODAY)
check("at most 6 stops; each pair and mode asked once", len(p.stops) <= 7 and len(ROUTED) == len(set(ROUTED)), len(ROUTED))

# ---------------------------------------------------------------- 2. flag off
print("\n== 2. flag off (default) = today")
trip, ids = seed()
conv = new_conv()
llm("navigate", {"page": "home"})
before = rows(ids)
turn(SCENARIO, conv, trip)
check("default is off", not SD.enabled())
check("the tool list is TOOLS itself", SENT["tools"] is agent.TOOLS, [t["function"]["name"] for t in SENT["tools"] or []])
check("no replan_today in the system prompt", "replan_today" not in SENT["system"])
llm("replan_today", EXTRACTED)
r = turn(SCENARIO, conv, trip)
check("a replan_today call is an unknown tool; no state, no change", r.error_code == "unknown_tool"
      and SD.load_state(R, USER, conv) is None and rows(ids) == before, (r.action, r.error_code))

os.environ["VOICE_SAVE_MY_DAY"] = "true"
llm("navigate", {"page": "home"})
turn("home kholo", new_conv(), trip)
check("flag on: the tool is offered and the prompt has its lines",
      any(t["function"]["name"] == "replan_today" for t in SENT["tools"]) and "- replan_today:" in SENT["system"])
on_prompt = SENT["system"]
check("... and no other prompt line changed", on_prompt.replace(SD.PROMPT_LINES, "", 1) ==
      on_prompt.replace(SD.PROMPT_LINES, "") and SD.PROMPT_LINES in on_prompt and SD.PROMPT_LINES not in agent.SYSTEM_PROMPT)

# ---------------------------------------------------------------- 3. the scenario reaches the model in every language
print("\n== 3. the scenario is not caught by an earlier branch")
for lang, text in (("hi", SCENARIO),
                   ("hi", "ट्रेन 90 मिनट लेट है। माँ ज़्यादा चल नहीं सकती। होटल चेक-इन करना है और आरती मिस नहीं करनी। अब क्या करें?"),
                   ("en", "My train is 90 minutes late. Mum can't walk much. We need to check in and must not miss the aarti. What now?"),
                   ("bn", "ট্রেন ৯০ মিনিট লেট। মা বেশি হাঁটতে পারেন না। হোটেলে চেক-ইন করতে হবে আর আরতি মিস করা যাবে না। এখন কী করব?")):
    llm("replan_today", EXTRACTED)
    r = turn(text, new_conv(), trip, lang=lang)
    check(f"{lang}: the model is asked, then OUR code asks the arrival time", H.LLM["calls"] == 1 and r.step == "ask"
          and r.action == "smart_ask" and "?" in r.reply_text, (H.LLM["calls"], r.action, r.reply_text))

# ---------------------------------------------------------------- 4. questions, one at a time; two arrival times
print("\n== 4. the same trip, an early and a late arrival")
trip, ids = seed()
before = rows(ids)
_t, _i, conv, q1, q2, early = run_scenario("4 baje", trip=trip, ids=ids)
check("question 1: the arrival time at the station (one question)", q1.reply_text == "Aap station kitne baje pahunchoge?", q1.reply_text)
check("question 2: the event time (the plan has none)", q2.reply_text == "Ganga aarti kitne baje hai?", q2.reply_text)
text = (early.pending_confirmation or {}).get("summary", "")
check("early (4 PM): a feasible plan, hotel before the aarti, using the given 7:00 PM",
      early.pending_confirmation and "Hotel Ganges View check-in 4:" in text and "Ganga aarti 7:00 PM" in text
      and "nahi ho payega" not in text, text)
check("... conditional on that time, with the walking assumption and the estimates",
      "Yeh plan tabhi theek hai jab Ganga aarti 7:00 PM par ho." in text and "600 meter" in text and "andaaza" in text, text)
check("... says when to leave, who stays booked, and asks", "tak nikal jaiye" in text and "Booked silk weaving show waise hi rahega." in text
      and text.endswith("Apply karun?"), text)
check("... starts from the station (said as an assumption)", "Varanasi Junction se chaloge" in text, text)
check("nothing is saved before the yes", rows(ids) == before, rows(ids))
pc = P.get(R, USER, conv)
changed_ids = {a["activityId"] for a in pc["data"]["actions"]}
check("the changes name only today's unfinished, unbooked activities", changed_ids and changed_ids <= {ids["lunch"], ids["hotel"], ids["sarnath"]},
      pc["data"]["actions"])
llm("navigate", {"page": "home"})
done = turn("haan", conv, trip)
after = rows(ids)
check("'haan': applied by code", done.action == "smart_applied" and H.LLM["calls"] == 0 and {"type": "refresh", "what": "itinerary"} in done.ui_actions,
      (done.action, done.error_code, done.reply_text))
check("today's editable stops changed: hotel moved after 4 PM, far Sarnath removed", after["hotel"][0].startswith("04:") and after["sarnath"] is None, after)
check("done, booked and tomorrow untouched", all(after[k] == before[k] for k in ("done", "booked", "tomorrow")), after)
r = turn("haan", conv, trip)
check("a second 'haan' applies nothing again", rows(ids) == after, r.action)

trip, ids = seed()
before = rows(ids)
_t, _i, conv, _q1, _q2, late = run_scenario("shaam 6:40", trip=trip, ids=ids)
text = late.reply_text
check("late (6:40 PM): says why it doesn't fit and offers the fallback",
      ("hotel nahi ho payega" in text or "Time kam hai" in text or "nahi pahunch payenge" in text) and text.endswith("Apply karun?"), text)
check("... still nothing saved", rows(ids) == before)
r = turn("nahi", conv, trip)
check("'nahi': nothing changes", r.action == "smart_cancel" and rows(ids) == before and P.get(R, USER, conv) is None, r.action)

# ---------------------------------------------------------------- 5. stale
print("\n== 5. today changed after the preview")
for label, change in (("a stop was marked done", {"is_done": True}), ("a time was edited", {"time_slot": "05:00 PM"}),
                      ("a stop got booked", {"booking_reference_id": "BK2"})):
    trip, ids, conv, *_ = run_scenario("4 baje")
    with database.SessionLocal() as db:
        for k, v in change.items():
            setattr(db.get(ItineraryActivityModel, ids["lunch"]), k, v)
        db.commit()
    before = rows(ids)
    r = turn("haan", conv, trip)
    check(f"{label}: refused, nothing applied", r.action == "smart_failed" and r.error_code == "stale" and rows(ids) == before,
          (r.action, r.error_code))
trip, ids, conv, *_ = run_scenario("4 baje")
before = rows(ids)
NOW["at"] = datetime(2026, 12, 11, 9, 0, tzinfo=IST)
r = turn("haan", conv, trip)
check("confirmed the next day: refused", r.error_code == "stale" and rows(ids) == before, r.error_code)
NOW["at"] = datetime(2026, 12, 10, 14, 0, tzinfo=IST)

# ---------------------------------------------------------------- 6. never an invented time
print("\n== 6. a time the user did not say is dropped")
got = SD.clean_args({"event_name": "aarti", "event_time": "18:45", "arrival_time": "16:00"}, "4 baje pahunchenge, aarti miss nahi karni")
check("the model's event time is not in the sentence: dropped; the said arrival is kept", "event_time" not in got and got["arrival"] == 960, got)
got = SD.clean_args({"event_time": "18:45", "delay_minutes": 90}, "train late hai, aarti miss nahi karni")
check("no time in the sentence: no time and no delay", "event_time" not in got and "delay" not in got, got)
check("answers: '6 baje' after 2 PM is 6 PM; 'subah 6 baje' stays AM; other talk is not a time",
      SD.parse_time_answer("6 baje", 14 * 60) == 1080 and SD.parse_time_answer("subah 6 baje", 0) == 360
      and SD.parse_time_answer("शाम 7 बजे", 0) == 1140 and SD.parse_time_answer("Explore kholo 2", 0) is None)
trip, ids = seed(extra=[("aarti", "Ganga Aarti at Dashashwamedh Ghat", "06:45 PM", "SIGHTSEEING", GHAT, {})])
conv = new_conv()
llm("replan_today", {"arrival_time": "16:00", "event_name": "aarti"})
r = turn("4 baje station pahunchenge, aarti miss nahi karni", conv, trip)
card = (r.pending_confirmation or {}).get("summary", "")
check("an event time in the plan is used, and said to be unconfirmed (no 'conditional on your time')",
      "aapke plan se liya hai" in card and "tabhi theek hai" not in card, card)

from types import SimpleNamespace  # noqa: E402
titles = lambda *t: [SimpleNamespace(title=x) for x in t]  # noqa: E731
check("'aarti' is not an Art Gallery, 'Ganga aarti' not a Ganga boat ride; आरती finds the aarti",
      SD._sounds_like("aarti", titles("City Art Gallery")) is None and SD._sounds_like("Ganga aarti", titles("Ganga boat ride")) is None
      and SD._sounds_like("आरती", titles("Evening Aarti")) is not None
      and SD._sounds_like("Ganga aarti", titles("Ganga Aarti at Dashashwamedh Ghat")) is not None)
trip, ids = seed()
conv = new_conv()
llm("replan_today", {"arrival_time": "21:00"})
r = turn("9 baje pahunchenge, ab kya karein", conv, trip, location=(25.30, 83.00))
pc = P.get(R, USER, conv)
check("a hotel entry the user did not mention is never removed or moved",
      all(a["activityId"] != ids["hotel"] for a in (pc or {}).get("data", {}).get("actions", [])), r.reply_text)

print("\n== 7. where things are")
trip, ids = seed()
conv = new_conv()
llm("replan_today", {"arrival_time": "16:00", "event_name": "puja"})
r = turn("4 baje pahunchenge, puja miss nahi karni", conv, trip)
r = turn("7 baje", conv, trip)
check("an event that can't be found: its place is asked", r.reply_text.startswith("puja kahan hai?"), r.reply_text)
llm("navigate", {"page": "explore"})
r = turn("Explore kholo", conv, trip)
check("another request while a question waits: still ours, no other tool runs, the question stays",
      not r.ui_actions and r.reply_text.startswith("puja kahan hai?") and SD.load_state(R, USER, conv) is not None,
      (r.ui_actions, r.reply_text))
r = turn("rehne do", conv, trip)
check("... 'rehne do' drops it", r.action == "smart_cancel" and SD.load_state(R, USER, conv) is None, r.action)
conv = new_conv()
llm("replan_today", {"hotel": True})
r = turn("hotel pahunchna hai, ab kya karein", conv, trip)
check("no arrival and no location: asks where they start", r.reply_text == "Aap kahan se shuru karoge?", r.reply_text)
r = turn("Assi Ghat", conv, trip)
check("... the answer is searched and the plan built",
      r.pending_confirmation and "Assi Ghat se chaloge" in r.pending_confirmation["summary"], r.reply_text)
conv = new_conv()
r = turn("hotel pahunchna hai, ab kya karein", conv, trip, location=(25.30, 83.00))
check("with the device location: no question", r.pending_confirmation, r.reply_text)
llm("replan_today", {"delay_minutes": 90, "event_name": "aarti"})
trip, ids = seed(extra=[("train", "Arrive Varanasi Junction", "02:30 PM", "TRANSIT", STATION, {})])
r = turn("train 90 minute late hai, aarti miss nahi karni", new_conv(), trip)
check("a delay + the plan's train time: arrival worked out, no arrival question",
      r.reply_text == "aarti kitne baje hai?" or r.reply_text == "Ganga aarti kitne baje hai?", r.reply_text)

print("\n== 8. no plan today / no trip / route quota")
conv = new_conv()
llm("replan_today", EXTRACTED)
r = turn(SCENARIO, conv, None)
check("no trip open: the usual 'open a trip' line", r.action == "smart_no_trip", r.action)
trip, ids = seed()
NOW["at"] = datetime(2027, 3, 1, 10, 0, tzinfo=IST)
r = turn(SCENARIO, new_conv(), trip)
check("nothing today: said, nothing asked", r.error_code == "no_today", r.error_code)
NOW["at"] = datetime(2026, 12, 10, 14, 0, tzinfo=IST)
from services import routes_service as RS  # noqa: E402


def no_routes(user_id):
    def route(a, b, mode):
        raise RS.RouteUnavailable()
    return route


before = rows(ids)
SD.route_function = no_routes
*_x, r = run_scenario("4 baje", trip=trip, ids=ids)
check("routes unavailable: no plan, no guess, nothing pending", r.error_code == "routes_unavailable" and not r.pending_confirmation
      and rows(ids) == before, (r.error_code, r.reply_text))
SD.route_function = lambda user_id: fake_route

print("\n== 9. the other voice routes with the flag on")
trip, ids = seed()
for text, tool, args, target, attr in (
        ("lunch ki jagah koi aur do", "swap_activity", {}, A, "swap_activity"),
        ("aaj ka route chhota karo", "optimize_day", {"day": "today"}, smart, "propose"),
        ("aaj baarish hai, plan badlo", "weather_replan", {"day": "today"}, smart, "propose")):
    with mock.patch.object(target, attr, return_value=agent.AgentResult("ok", action="marker")) as spy:
        llm(tool, args)
        r = turn(text, new_conv(), trip)
        check(f"{tool}: dispatched as before", spy.call_count == 1 and r.action == "marker" and H.LLM["calls"] == 1, (r.action, spy.call_count))
llm("navigate", {"page": "explore"})
r = turn("Explore kholo", new_conv(), trip)
check("Explore still opens", any(a.get("to") == "/explore" for a in r.ui_actions), r.ui_actions)
conv = new_conv()
D.save(R, USER, conv, D.TripDraftState())
llm("update_trip_draft", {"adults": 2})
r = turn("do log", conv, None)
check("the trip draft still fills", D.load(R, USER, conv).adults == 2 and r.action == "trip_draft", r.action)

print("\n== 10. routes: each pair asked once; packs have the sentences")
import importlib  # noqa: E402
real = importlib.reload  # noqa: F841
from voice import lang_packs  # noqa: E402
for code in ("gu", "kn", "ml", "mr", "od", "pa", "ta", "te"):
    lang_packs.install(code)
    check(f"{code}: every Save My Day sentence", all(SD.TEXT[k].get(code) for k in SD.TEXT), [k for k in SD.TEXT if not SD.TEXT[k].get(code)])
calls = []


async def fake_compute(a, b, c, d, mode, user_id=None):
    calls.append((a, b, c, d, mode))
    return {"duration_s": 61, "distance_m": 100}


import voice.tools.save_day as module  # noqa: E402
spec = importlib.util.spec_from_file_location("sd_fresh", module.__file__)
fresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fresh)
with mock.patch.object(RS, "compute_route", fake_compute):
    route = fresh.route_function(USER)
    first, again = route((1.0, 2.0), (3.0, 4.0), "walk"), route((1.0, 2.0), (3.0, 4.0), "walk")
check("the real route function: one call per pair, minutes rounded up", len(calls) == 1 and first == again == (2, 100.0), (calls, first))

os.environ.pop("VOICE_SAVE_MY_DAY", None)
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
