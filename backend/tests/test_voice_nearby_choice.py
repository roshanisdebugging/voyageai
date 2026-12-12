"""
"I want to go out" with no destination: trip or nearby outing? (VOICE_NEARBY_CHOICE) + the half-day plan line.
Run from backend/: python -m tests.test_voice_nearby_choice
No network, no real DB / Redis / AI: the harness (tests/voice_route_harness.py) gives an in-memory Redis and SQLite and
replaces the model; the place search and the current-city lookup are fakes. Nothing is written anywhere.

Covers: the trigger fires on Hindi / Hinglish / English / Bengali wishes and on nothing else (a place, a question, a page
request, an open trip or draft); the question; trip -> the normal draft; nearby -> a prefilled draft (current city,
today / tomorrow after 16:00, no origin, no travel reserve, no purpose / area question, the day-part question only for
nearby); no location -> the city asked once; unclear -> asked once more then the normal path; an unrelated message clears
the state; the flag off = today; HALF adds ONE prompt line, FULL / absent leave the prompt unchanged; dayPart through trip
creation; the sentences in every language pack; the same brain on the LiveKit route.
"""
import contextlib
import io
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
os.environ["VOICE_TTS_ENABLED"] = "false"
os.environ.pop("VOICE_NEARBY_CHOICE", None)

import tests.voice_route_harness as H  # noqa: E402  first: patches dotenv, the DB, Redis and the model

import database  # noqa: E402
import payment_models  # noqa: E402,F401  (trip creation reads the plan tables)
import places  # noqa: E402
import trip_lifecycle  # noqa: E402
import budget_guard  # noqa: E402
import itinerary_service  # noqa: E402
from voice import agent, draft as D, nearby_choice as NC, origin_suggest  # noqa: E402
from voice import lang_packs  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)
from billing.seed import seed_plans  # noqa: E402
with database.SessionLocal() as _db:
    seed_plans(_db)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


R = H.fake_redis
USER = "usr_nearby_test"
IST = timezone(timedelta(hours=5, minutes=30))


def pl(pid, name, lat, lng, city):
    return [{"id": pid, "place_id": pid, "name": name, "latitude": lat, "longitude": lng, "city": city}]


JAIPUR = pl("ChIJjpr", "Jaipur", 26.91, 75.79, "Jaipur, Rajasthan, India")
GOA = pl("ChIJgoa", "Goa", 15.29, 74.12, "Goa, India")
PUNE = pl("ChIJpune", "Pune", 18.52, 73.86, "Pune, Maharashtra, India")
PLACES = {"jaipur": JAIPUR, "goa": GOA, "pune": PUNE, "जयपुर": JAIPUR}
GOOGLE = []


def fake_search(q):
    GOOGLE.append(q)
    return PLACES.get(q.strip().lower(), [])


places.search_places = fake_search
BHOPAL = D.place_ref(pl("ChIJbpl", "Bhopal", 23.26, 77.41, "Bhopal, Madhya Pradesh, India")[0], "Bhopal")
CITY = {"ref": BHOPAL, "calls": 0}


def fake_current_city(position, find_place_fn=None, reverse_fn=None):
    CITY["calls"] += 1
    return CITY["ref"]


origin_suggest.current_city = fake_current_city
LOC = (23.26, 77.41)


def llm(tool=None, args=None, text="Theek hai."):
    """The model of the next turns: always this one tool call (or this text)."""
    H.LLM["calls"] = 0
    H.LLM["fn"] = (lambda messages: {"content": None, "tool_calls": [{"name": tool, "arguments": args or {}}]}) if tool \
        else (lambda messages: {"content": text, "tool_calls": []})


def turn(text, conv, *, trip=None, loc=None, lang="hi", language=None):
    """language = the user's chosen voice language ("bn"), as the app sends it; None = auto."""
    extra = {"language": language} if language else {}
    return agent.run_agent(text, lang, user_id=USER, conversation_id=conv, screen="/home", trip=trip, redis_conn=R,
                           origin_location=loc, **extra)


def new_conv():
    return f"conv_nb_{uuid.uuid4().hex[:6]}"


def draft(conv):
    return D.load(R, USER, conv)


def state(conv):
    return NC.load(R, USER, conv)


TRIP = agent.TripInfo(title="Goa Tour Package", start_date="2027-01-10", end_date="2027-01-12", id="trip_x")

# ---------------------------------------------------------------- 1. the trigger
print("== 1. the trigger: wishes to go out fire")
FIRES = {
    "Devanagari": ["मुझे कहीं घूमने जाना है", "मुझे कहीं घूमने जाने का प्लान कर, मन हो रहा है", "कहीं घूमने का मन है",
                   "मुझे बाहर घूमने जाना है"],
    "Hinglish": ["mujhe ghoomne jaana hai", "Kahin ghoomne ka mann hai", "mujhe kahin ghumne jana hai", "ghoomne chalte hain",
                 "Mujhe kahin ghoomne jaana hai, mann ho raha hai."],
    "English": ["I want to go out", "I feel like going out somewhere", "I want to go for a trip", "let's go out",
                "I wanna go on an outing"],
    "Bengali": ["আমি কোথাও ঘুরতে যেতে চাই", "কোথাও ঘুরতে যেতে ইচ্ছে করছে", "আমার ঘুরতে যাওয়ার ইচ্ছে হচ্ছে",
                "কোথাও একটু বেড়াতে যেতে মন চাইছে"],
}
for lang, phrases in FIRES.items():
    bad = [p for p in phrases if not NC.is_go_out_statement(p)]
    check(f"{lang}: every phrase fires ({len(phrases)})", not bad, bad)

print("\n== 2. ... and nothing else does")
QUIET = {
    "a place is named": ["Goa ghoomne jaana hai", "मुझे जयपुर घूमने जाना है", "I want to go out in Pune", "Jaipur mein ghoomne jaana hai",
                         "আমি কলকাতা ঘুরতে যেতে চাই"],
    "a question": ["कहाँ घूमने जाना सही रहेगा", "kahan ghoomne jaana chahiye", "should I go out?", "mujhe ghoomne jaana hai?",
                   "कहाँ जाना अभी सही रहेगा?", "কোথায় ঘুরতে যাব"],
    "a page / a request": ["Ghoomne ki jagah dikhao", "Explore kholo", "show me the explore page", "ghoomne ki jagah batao",
                           "घूमने की जगह दिखाओ"],
    "other routes": ["kya dekhna chahiye", "Goa jana hai", "Nayi trip banani hai", "plan a new trip", "kal Goa mein baarish hogi",
                     "ghoomne kal jaana hai 25 tarikh ko", "Mere saare trips batao"],
}
for why, phrases in QUIET.items():
    bad = [p for p in phrases if NC.is_go_out_statement(p)]
    check(f"does not fire: {why}", not bad, bad)

print("\n== 3. in the agent: only with no draft, no trip, nothing pending")
conv = new_conv()
llm("navigate", {"page": "home"})
r = turn("mujhe ghoomne jaana hai", conv)
check("fires with nothing open: the question, no model call", r.action == "nearby_choice" and H.LLM["calls"] == 0
      and r.reply_text == "Trip pe jaana hai ya aaspaas ghoomna hai?", (r.action, r.reply_text, H.LLM["calls"]))
check("the state awaiting_trip_or_nearby is kept", (state(conv) or {}).get("stage") == NC.AWAITING_CHOICE, state(conv))
conv = new_conv()
r = turn("I want to go out", conv)
check("English reply", r.reply_text == "Do you want to go on a trip, or just go out nearby?", r.reply_text)
conv = new_conv()
r = turn("আমি কোথাও ঘুরতে যেতে চাই", conv, lang="bn", language="bn")
check("Bengali reply (voice language Bengali)", r.reply_text == "ট্রিপে যেতে চান, নাকি কাছাকাছি ঘুরতে চান?", r.reply_text)
r = turn("কাছাকাছি", conv, lang="bn", language="bn", loc=LOC)
check("Bengali: 'কাছাকাছি' answers it (nearby), the next question in Bengali", (draft(conv) or D.TripDraftState()).nearby
      and D.QUESTIONS["adults"]["bn"] in r.reply_text, r.reply_text)
conv = new_conv()
turn("আমি কোথাও ঘুরতে যেতে চাই", conv, lang="bn", language="bn")
r = turn("ট্রিপ", conv, lang="bn", language="bn")
check("Bengali: 'ট্রিপ' answers it (trip), the destination asked in Bengali", D.QUESTIONS["destination"]["bn"] in r.reply_text, r.reply_text)

conv = new_conv()
llm("navigate", {"page": "home"})
r = turn("mujhe ghoomne jaana hai", conv, trip=TRIP)
check("a trip is open: not fired, the normal path (model) runs", r.action != "nearby_choice" and H.LLM["calls"] == 1
      and state(conv) is None, (r.action, H.LLM["calls"]))
conv = new_conv()
d = D.TripDraftState(destination=D.place_ref(GOA[0], "Goa"))
D.save(R, USER, conv, d)
llm("navigate", {"page": "home"})
r = turn("mujhe ghoomne jaana hai", conv)
check("a trip draft is open: not fired, the normal path runs", r.action != "nearby_choice" and H.LLM["calls"] == 1
      and state(conv) is None, (r.action, H.LLM["calls"]))

print("\n== 4. every other voice route is as before (the model is still reached)")
ROUTES = [
    ("Ghoomne ki jagah dikhao", "navigate", {"page": "explore"}, lambda r: any(a.get("to") == "/explore" for a in r.ui_actions)),
    ("kya dekhna chahiye", "cant_help", {"reason": "unclear"}, lambda r: r.action == "unclear"),
    ("Nayi trip banani hai", "navigate", {"page": "plan_trip"}, lambda r: any(a.get("to") == "/trips/new" for a in r.ui_actions)),
    ("Explore kholo", "navigate", {"page": "explore"}, lambda r: any(a.get("to") == "/explore" for a in r.ui_actions)),
    ("kal Goa mein baarish hogi", "cant_help", {"reason": "off_topic"}, lambda r: r.action == "decline"),
]
for text, tool, args, ok in ROUTES:
    conv = new_conv()
    llm(tool, args)
    r = turn(text, conv)
    check(f"{text!r}: the model decides ({tool})", H.LLM["calls"] == 1 and r.action != "nearby_choice" and ok(r)
          and state(conv) is None, (r.action, r.ui_actions, H.LLM["calls"]))
conv = new_conv()
llm("update_trip_draft", {"destination": "Goa"})
r = turn("Goa jana hai", conv)
check("'Goa jana hai' still starts the draft (destination Goa)", H.LLM["calls"] == 1 and (draft(conv).destination or {}).get("name") == "Goa"
      and not draft(conv).nearby, r.reply_text)
check("weather: the get_weather tool description / prompt lines are untouched",
      "ANY weather question" in agent.SYSTEM_PROMPT and agent.WEATHER_TOOL["function"]["name"] == "get_weather")

# ---------------------------------------------------------------- 5. the answers
print("\n== 5. 'trip' -> the normal draft flow")
conv = new_conv()
turn("mujhe kahin ghoomne jaana hai", conv)
llm("navigate", {"page": "home"})
r = turn("trip pe", conv)
check("'trip': state cleared, an empty draft, the destination asked, no model call",
      state(conv) is None and draft(conv) is not None and not draft(conv).nearby and "Kahan jaana hai?" in r.reply_text
      and H.LLM["calls"] == 0 and r.action == "trip_draft", (r.reply_text, r.action, H.LLM["calls"]))
for word, lang in (("ट्रिप", "hi"), ("safar", "hi"), ("yatra", "hi"), ("trip", "en"), ("ট্রিপ", "bn")):
    conv = new_conv()
    turn("mujhe ghoomne jaana hai", conv)
    r = turn(word, conv)
    check(f"'{word}' is the trip answer", r.action == "trip_draft" and state(conv) is None, (r.action, r.reply_text))

print("\n== 6. 'nearby' -> a prefilled draft in the user's city")
real_now = NC.now_ist
NC.now_ist = lambda: datetime(2026, 12, 9, 10, 30, tzinfo=IST)
conv = new_conv()
turn("mujhe kahin ghoomne jaana hai", conv)
CITY["calls"] = 0
r = turn("aaspaas", conv, loc=LOC)
d = draft(conv)
check("a draft with the current city as the destination", d is not None and (d.destination or {}).get("id") == "ChIJbpl"
      and CITY["calls"] == 1, (d and d.destination))
check("dates: start = end = today", d.start_date == d.end_date == "2026-12-09", (d.start_date, d.end_date))
check("origin: none, never asked or offered", d.origin_city is None and d.origin_skipped and not d.wants_origin()
      and not d.may_suggest_origin(), d.origin_city)
check("a one-day nearby outing; dates not read back; no purpose / area asked",
      d.nearby and d.dates_confirmed and d.purpose_skipped and d.area_skipped and not d.wants_purpose() and not d.wants_area())
check("state cleared; no model call; the next question is people (adults + children)",
      state(conv) is None and H.LLM["calls"] == 0 and r.reply_text.startswith("Bhopal.")
      and D.QUESTIONS["adults"]["hi"] in r.reply_text and D.QUESTIONS["children"]["hi"] in r.reply_text
      and D.QUESTIONS["day_part"]["hi"] not in r.reply_text, r.reply_text)
check("no travel reserve: no origin -> round-trip reserve 0, and the budget check has none",
      budget_guard.cheapest_round_trip(None, d.destination, 2) == 0
      and budget_guard.assess_budget(3000, 1, 2, 0, None, d.destination)["travelReserve"] == 0)
check("still missing: people, budget, day part", d.missing_fields() == ["adults", "children", "budget_inr", "day_part"], d.missing_fields())

print("   ... the rest of the conversation (full day)")
llm("update_trip_draft", {"adults": 2, "children": 0})
r = turn("do log, koi bachcha nahi", conv)
check("next: budget and the day-part question together", D.QUESTIONS["budget_inr"]["hi"] in r.reply_text
      and "Poora din ya aadha din?" in r.reply_text and "Kis kaam se" not in r.reply_text and "area" not in r.reply_text.lower(), r.reply_text)
llm("navigate", {"page": "home"})
r = turn("poora din", conv)
check("'poora din' alone while the budget is missing: day part FULL saved, budget asked again, no model call",
      draft(conv).day_part == "FULL" and H.LLM["calls"] == 0 and D.QUESTIONS["budget_inr"]["hi"] in r.reply_text
      and "Poora din" not in r.reply_text, (draft(conv).day_part, r.reply_text, H.LLM["calls"]))
llm("update_trip_draft", {"budget_inr": 3000})
r = turn("teen hazaar", conv)
d = draft(conv)
ra_open = [a for a in r.ui_actions if a.get("type") == "open_review"]
check("ready: the review page opens with the draft (today, no origin, dayPart FULL), a Confirm card",
      r.step == "ready" and ra_open and ra_open[0]["prefill"]["startDate"] == ra_open[0]["prefill"]["endDate"] == "2026-12-09"
      and ra_open[0]["prefill"]["origin"] is None and ra_open[0]["prefill"]["dayPart"] == "FULL"
      and ra_open[0]["prefill"]["destination"]["name"] == "Bhopal" and r.pending_confirmation, (r.step, r.ui_actions))

print("   ... half day said together with the budget")
conv = new_conv()
turn("ghoomne jaana hai", conv)
turn("nearby", conv, loc=LOC)
llm("update_trip_draft", {"adults": 1, "children": 0})
turn("main akela, koi bachcha nahi", conv)
llm("update_trip_draft", {"budget_inr": 2000})
r = turn("do hazaar budget, aadha din", conv)
open_review = [a for a in r.ui_actions if a.get("type") == "open_review"]
check("'budget 2000, aadha din': HALF set by code, budget by the model, ready with dayPart HALF",
      draft(conv).day_part == "HALF" and r.step == "ready" and open_review and open_review[0]["prefill"]["dayPart"] == "HALF"
      and open_review[0]["prefill"]["customBudgetAmount"] == 2000, (draft(conv).day_part, r.step, r.reply_text))
conv = new_conv()
turn("ghoomne jaana hai", conv)
turn("nearby", conv, loc=LOC)
for word, want in (("aadha din", "HALF"), ("पूरा दिन", "FULL"), ("half day", "HALF"), ("full day please", "FULL"), ("পুরো দিন", "FULL"),
                   ("অর্ধেক দিন", "HALF")):
    check(f"day part '{word}' -> {want}", NC.day_part_from(word) == want, NC.day_part_from(word))
check("both / neither -> None", NC.day_part_from("poora ya aadha din") is None and NC.day_part_from("kitna budget") is None)

print("\n== 7. after 16:00 the outing is tomorrow")
for hour, minute, want in ((15, 59, "2026-12-09"), (16, 0, "2026-12-10"), (16, 30, "2026-12-10"), (23, 50, "2026-12-10")):
    NC.now_ist = lambda h=hour, m=minute: datetime(2026, 12, 9, h, m, tzinfo=IST)
    conv = new_conv()
    turn("mujhe ghoomne jaana hai", conv)
    turn("aaspaas", conv, loc=LOC)
    d = draft(conv)
    check(f"{hour:02d}:{minute:02d} -> {want}", d.start_date == d.end_date == want, (d.start_date, d.end_date))
NC.now_ist = lambda: datetime(2026, 12, 9, 10, 30, tzinfo=IST)

print("\n== 8. no usable location: the city is asked once")
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
CITY["calls"] = 0
r = turn("aaspaas", conv, loc=None)
check("no location: 'Aap kis shehar mein ho?', no draft yet, the state waits for the city",
      r.reply_text == "Aap kis shehar mein ho?" and draft(conv) is None and (state(conv) or {}).get("stage") == NC.AWAITING_CITY
      and CITY["calls"] == 0, (r.reply_text, state(conv)))
llm("navigate", {"page": "home"})
GOOGLE.clear()
r = turn("Jaipur mein hoon", conv)
d = draft(conv)
check("the city is resolved by the existing place search, then the same prefilled draft",
      d is not None and d.nearby and (d.destination or {}).get("name") == "Jaipur" and d.start_date == d.end_date == "2026-12-09"
      and d.origin_city is None and state(conv) is None and H.LLM["calls"] == 0 and GOOGLE == ["jaipur"], (GOOGLE, r.reply_text))
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
CITY["ref"] = None
CITY["calls"] = 0
r = turn("aaspaas", conv, loc=LOC)
check("a location whose city can't be found -> the city is asked", r.reply_text == "Aap kis shehar mein ho?" and CITY["calls"] == 1, r.reply_text)
CITY["ref"] = BHOPAL
r = turn("Pune", conv)
check("'Pune' alone is the city", (draft(conv).destination or {}).get("name") == "Pune", r.reply_text)
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
turn("aaspaas", conv)
llm("cant_help", {"reason": "unclear"})
r = turn("kuch bhi", conv)
check("an answer that is no city: asked once only, the message goes the normal way, nothing left",
      state(conv) is None and draft(conv) is None and H.LLM["calls"] == 1, (r.action, state(conv)))
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
turn("aaspaas", conv)
llm("navigate", {"page": "explore"})
r = turn("Explore kholo", conv)
check("the city question is not a trap: a page request is processed normally", H.LLM["calls"] == 1 and state(conv) is None
      and any(a.get("to") == "/explore" for a in r.ui_actions), (r.ui_actions, state(conv)))

print("\n== 9. an unclear answer: asked once more, then the normal path")
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
llm("cant_help", {"reason": "unclear"})
r = turn("haan", conv)
check("'haan' to 'A or B?': the question again, still no model call", r.reply_text == "Trip pe jaana hai ya aaspaas ghoomna hai?"
      and H.LLM["calls"] == 0 and (state(conv) or {}).get("asks") == 2, (r.reply_text, state(conv)))
r = turn("kuch bhi", conv)
check("a second unclear answer: the state is cleared and the normal path (model) takes it", state(conv) is None
      and H.LLM["calls"] == 1 and r.action == "unclear", (r.action, H.LLM["calls"]))
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
r = turn("trip nahi, aaspaas", conv, loc=LOC)
check("'trip nahi, aaspaas' -> nearby", (draft(conv) or D.TripDraftState()).nearby, r.reply_text)
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
r = turn("trip aur aaspaas dono", conv)
check("both words -> unclear (asked again)", r.action == "nearby_choice" and (state(conv) or {}).get("asks") == 2, r.reply_text)

print("\n== 10. the state never swallows another message")
for text, tool, args in (("kal Goa mein baarish hogi?", "cant_help", {"reason": "off_topic"}),
                         ("Jaipur ghoomne jaana hai", "update_trip_draft", {"destination": "Jaipur"}),
                         ("Explore kholo", "navigate", {"page": "explore"}),
                         ("Meri trips dikhao", "list_my_trips", {}),
                         ("kya dekhna chahiye", "cant_help", {"reason": "unclear"})):
    conv = new_conv()
    turn("mujhe ghoomne jaana hai", conv)
    llm(tool, args)
    r = turn(text, conv)
    check(f"{text!r}: state cleared, the model decides", state(conv) is None and H.LLM["calls"] == 1 and r.action != "nearby_choice"
          and (draft(conv) is None or not draft(conv).nearby), (r.action, state(conv), H.LLM["calls"]))
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
llm("navigate", {"page": "home"})
turn("kya dekhna chahiye", conv)
r = turn("aaspaas", conv, loc=LOC)
check("after that, a bare 'aaspaas' is NOT taken as the answer any more", H.LLM["calls"] == 2 and draft(conv) is None, r.reply_text)
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
llm("navigate", {"page": "home"})
r = turn("aaspaas", conv, trip=TRIP, loc=LOC)
check("a trip opened meanwhile: the state is dropped, the normal path runs", H.LLM["calls"] == 1 and state(conv) is None
      and draft(conv) is None, r.action)

print("\n== 11. the day-part question only for nearby outings")
check("a normal draft never has day_part missing", "day_part" not in D.TripDraftState().missing_fields()
      and "day_part" not in D.TripDraftState(destination={"id": "x"}, start_date="2027-01-01", end_date="2027-01-03").missing_fields())
conv = new_conv()
llm("update_trip_draft", {"destination": "Goa", "start_date": "2027-01-10", "end_date": "2027-01-12", "adults": 2, "children": 0,
                          "budget_inr": 50000})
r = turn("Goa jaana hai das se baarah January, do log", conv)
check("a normal trip never asks it and its prefill has no dayPart", "aadha din" not in r.reply_text
      and "dayPart" not in D.prefill(draft(conv)), r.reply_text)
d2 = D.TripDraftState(nearby=True, start_date="2027-01-01", end_date="2027-01-03")
check("a nearby draft whose dates became longer has no day part", not d2.wants_day_part() and "day_part" not in d2.missing_fields())
check("the day-part question exists in hi / en / bn", D.QUESTIONS["day_part"] == {"hi": "Poora din ya aadha din?", "en": "Full day or half day?",
                                                                                 "bn": "পুরো দিন নাকি অর্ধেক দিন?"})
check("a nearby draft is only 'nearby' via code: the model's tool has no day_part / nearby argument",
      "day_part" not in agent.UPDATE_DRAFT_TOOL["function"]["parameters"]["properties"]
      and "nearby" not in agent.UPDATE_DRAFT_TOOL["function"]["parameters"]["properties"])

print("\n== 12. the flag: off = exactly today")
os.environ["VOICE_NEARBY_CHOICE"] = "false"
before = dict(R.data)
conv = new_conv()
llm("navigate", {"page": "explore"})
r = turn("mujhe kahin ghoomne jaana hai", conv)
check("off: the model decides (as today), no state, no Redis key of this feature for the turn",
      H.LLM["calls"] == 1 and r.action != "nearby_choice" and state(conv) is None
      and not any(k.startswith("voice:nearby") and conv in k for k in R.data) and set(R.data) - set(before) <= {
          k for k in R.data if conv in k and not k.startswith("voice:nearby")}
      and any(a.get("to") == "/explore" for a in r.ui_actions),
      (r.action, r.ui_actions))
check("off: enabled() is False; on again: True", not NC.enabled() and not (os.environ.update(VOICE_NEARBY_CHOICE="true") or False)
      and NC.enabled())
os.environ.pop("VOICE_NEARBY_CHOICE", None)
check("default (unset) = on", NC.enabled())
os.environ["VOICE_NEARBY_CHOICE"] = "0"
check("'0' = off", not NC.enabled())
os.environ.pop("VOICE_NEARBY_CHOICE", None)

print("\n== 13. the language packs: every pack has the three sentences")
PACKS = ["gu", "kn", "ml", "mr", "od", "pa", "ta", "te"]
for code in PACKS:
    lang_packs.install(code)
    q = agent._nearby_question(code)
    c = agent._nearby_city_question(code)
    p = D.QUESTIONS["day_part"].get(code)
    check(f"{code}: choice / city / day-part sentences present (not the English fallback)",
          q and c and p and q != agent._nearby_question("en") and c != agent._nearby_city_question("en")
          and p != D.QUESTIONS["day_part"]["en"], (q, c, p))

print("\n== 14. the half-day plan line (itinerary_service)")
AI = {"destination": {"name": "Bhopal", "latitude": 23.26, "longitude": 77.41, "country": "India"}, "totalDays": 1,
      "startDate": "2026-12-09", "preferencesSnapshot": {"travelStyles": ["BALANCED"]}, "budget": {"level": "MODERATE", "targetAmount": 3000},
      "adultsCount": 2, "childrenCount": 0, "origin": None, "purpose": None, "travelReserve": 0, "stayReserve": 0}
absent = itinerary_service.construct_ai_prompt(dict(AI))
full = itinerary_service.construct_ai_prompt({**AI, "dayPart": "FULL"})
half = itinerary_service.construct_ai_prompt({**AI, "dayPart": "HALF"})
LINE = "- Day part: a half-day outing, 2 to 3 activities, afternoon and evening only."
check("FULL == absent, byte for byte", full == absent)
check("absent has no day-part line", "Day part" not in absent and "half-day" not in absent)
check("HALF adds exactly ONE line, nothing else changes", half.count(LINE) == 1 and half.replace("\n" + LINE, "", 1) == absent,
      len(half) - len(absent))
check("HALF + a focused purpose: no line (it is a leisure line)", "Day part" not in itinerary_service.construct_ai_prompt(
    {**AI, "dayPart": "HALF", "purpose": {"type": "event", "text": "hackathon", "baseArea": None}}))

print("\n== 15. dayPart through trip creation")
check("_parse_day_part: HALF only for a one-day trip", trip_lifecycle._parse_day_part({"dayPart": "HALF"}, 1) == "HALF"
      and trip_lifecycle._parse_day_part({"dayPart": "half"}, 1) == "HALF"
      and trip_lifecycle._parse_day_part({"dayPart": "HALF"}, 2) == "FULL"
      and trip_lifecycle._parse_day_part({"dayPart": "FULL"}, 1) == "FULL"
      and trip_lifecycle._parse_day_part({"dayPart": "NIGHT"}, 1) == "FULL" and trip_lifecycle._parse_day_part({}, 1) == "FULL")
USR = SimpleNamespace(id=f"usr_nb_db_{uuid.uuid4().hex[:6]}")
DEST = {"name": "Bhopal", "city": "Bhopal", "country": "India", "latitude": 23.26, "longitude": 77.41}


def create(start, end, **extra):
    payload = {"destination": DEST, "startDate": start, "endDate": end, "adultsCount": 2, "childrenCount": 0, "budgetAmount": 3000,
               "clientRequestId": f"req_{uuid.uuid4().hex[:8]}", **extra}
    with mock.patch.object(trip_lifecycle, "enqueue_itinerary_generation", lambda tid: True), \
            mock.patch("media_service.media_service.resolve_cover_media", lambda d: {}), database.SessionLocal() as db:
        with contextlib.redirect_stdout(io.StringIO()):
            trip = trip_lifecycle.create_trip_for_user(db, USR, None, None, payload)
        from models_trip import TripModel
        row = db.get(TripModel, trip["id"])
        return dict(row.preferences_snapshot or {})


d0 = "2027-03-10"
check("HALF on a one-day trip -> kept in the snapshot", create(d0, d0, dayPart="HALF").get("dayPart") == "HALF")
check("FULL / absent -> nothing stored (as before)", "dayPart" not in create(d0, d0, dayPart="FULL") and "dayPart" not in create(d0, d0))
check("HALF on a 2-day trip -> ignored", "dayPart" not in create(d0, "2027-03-11", dayPart="HALF", budgetAmount=30000))
snap = {"travelStyles": ["BALANCED"], "dayPart": "HALF"}
check("the snapshot's dayPart is not dumped as a preference into the prompt input",
      "dayPart" not in {k: v for k, v in snap.items() if k not in ("planCard", "dayPart")})

print("\n== 15b. being outside is not wanting to go out")
for text in ("main bahar hoon", "main ghoom raha hoon", "mujhe ghoomna lagta hai", "मैं बाहर हूं", "আমি বাইরে আছি"):
    check(f"does not fire: {text!r}", not NC.is_go_out_statement(text))
for text in ("mujhe bahar jaana hai", "bahar ghoomne chalo", "মন চাইছে বাইরে যেতে"):
    check(f"fires: {text!r}", NC.is_go_out_statement(text))

print("\n== 15c. a new destination turns the outing back into an ordinary trip")


def nearby_conv(answer="aaspaas"):
    conv = new_conv()
    turn("mujhe ghoomne jaana hai", conv)
    turn(answer, conv, loc=LOC)
    return conv


conv = nearby_conv()
llm("update_trip_draft", {"destination": "Goa"})
r = turn("Goa jaana hai", conv)
d = draft(conv)
check("not nearby any more: no code-set date, origin and purpose may be asked again, no day part",
      not d.nearby and d.start_date is None and d.end_date is None and not d.origin_skipped and not d.purpose_skipped
      and not d.dates_confirmed and "day_part" not in d.missing_fields() and "aadha din" not in r.reply_text, (d, r.reply_text))
conv = nearby_conv()
llm("update_trip_draft", {"destination": "Goa", "start_date": "2027-01-10", "end_date": "2027-01-12"})
turn("Goa, das se baarah January", conv)
check("dates said in the same sentence are kept", (draft(conv).start_date, draft(conv).end_date) == ("2027-01-10", "2027-01-12"),
      (draft(conv).start_date, draft(conv).end_date))
conv = nearby_conv()
llm("update_trip_draft", {"destination": "Bhopal", "adults": 2})
PLACES["bhopal"] = pl("ChIJbpl", "Bhopal", 23.26, 77.41, "Bhopal, Madhya Pradesh, India")
turn("do log", conv)
check("the model re-sending the same city keeps it nearby", draft(conv).nearby and draft(conv).start_date == "2026-12-09")

print("\n== 15d. the day part is read only when it is about the day")
conv = nearby_conv()
llm("update_trip_draft", {"adults": 2, "children": 0})
turn("do log, koi bachcha nahi", conv)
llm("update_trip_draft", {"budget_inr": 3000})
turn("pura budget teen hazaar", conv)
check("'pura budget teen hazaar' does not set FULL", draft(conv).day_part is None, draft(conv).day_part)
check("'do log, poora din' does", NC.day_part_answer("do log, poora din") == "FULL")
conv = nearby_conv("aaspaas, aadha din")
check("'aaspaas, aadha din' answers both: nearby and HALF", draft(conv) is not None and draft(conv).nearby
      and draft(conv).day_part == "HALF", draft(conv))
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
turn("aaspaas, aadha din", conv)
turn("Pune", conv)
check("... also when the city had to be asked", draft(conv).day_part == "HALF", draft(conv))

print("\n== 15e. 'which city?' only takes a city")
for text in ("cancel", "rehne do", "chhodo", "Goa jaana hai", "বাতিল"):
    conv = new_conv()
    turn("mujhe ghoomne jaana hai", conv)
    turn("aaspaas", conv)
    llm("cant_help", {"reason": "unclear"})
    GOOGLE.clear()
    turn(text, conv)
    check(f"{text!r}: no place search, no draft, the normal path", not GOOGLE and draft(conv) is None and state(conv) is None
          and H.LLM["calls"] == 1, (GOOGLE, H.LLM["calls"]))
PLACES["chai point"] = [{**pl("ChIJshop", "Chai Point", 26.9, 75.8, "Jaipur, Rajasthan, India")[0], "types": ["cafe", "store"]}]
conv = new_conv()
turn("mujhe ghoomne jaana hai", conv)
turn("aaspaas", conv)
llm("cant_help", {"reason": "unclear"})
turn("Chai Point", conv)
check("a shop is not taken as the city", draft(conv) is None and H.LLM["calls"] == 1, draft(conv))

print("\n== 15f. the pack languages: wish, answers, day part")
SAID = {  # wish, a place request, trip, nearby, half day
    "ta": ("எனக்கு எங்கயாவது சுத்தணும்", "சுத்த இடம் காட்டுங்க", "ட்ரிப்", "பக்கத்துல", "அரை நாள்"),
    "te": ("నాకు ఎక్కడికైనా వెళ్ళాలని ఉంది తిరగడానికి", "తిరగడానికి చోటు చూపించండి", "ట్రిప్", "దగ్గరలో", "సగం రోజు"),
    "kn": ("ನನಗೆ ಎಲ್ಲಾದರೂ ಸುತ್ತಾಡಬೇಕು", "ಸುತ್ತಾಡಲು ಜಾಗ ತೋರಿಸಿ", "ಟ್ರಿಪ್", "ಹತ್ತಿರದಲ್ಲೇ ಸಾಕು", "ಅರ್ಧ ದಿನ"),
    "ml": ("എനിക്ക് എവിടെയെങ്കിലും കറങ്ങാൻ പോകണം", "കറങ്ങാൻ സ്ഥലം കാണിക്കൂ", "ട്രിപ്പ്", "അടുത്ത് മതി", "അര ദിവസം"),
    "mr": ("मला कुठेतरी फिरायला जायचं आहे", "फिरायला जागा दाखवा", "ट्रिप", "जवळपास", "अर्धा दिवस"),
    "gu": ("મને ક્યાંક ફરવા જવું છે", "ફરવા જગ્યા બતાવો", "ટ્રિપ", "આસપાસ", "અડધો દિવસ"),
    "pa": ("ਮੈਨੂੰ ਕਿਤੇ ਘੁੰਮਣ ਜਾਣਾ ਹੈ", "ਘੁੰਮਣ ਦੀ ਜਗ੍ਹਾ ਦਿਖਾਓ", "ਟ੍ਰਿਪ", "ਨੇੜੇ", "ਅੱਧਾ ਦਿਨ"),
    "od": ("ମୁଁ କୁଆଡେ ବୁଲିବାକୁ ଯିବାକୁ ଚାହୁଁଛି", "ବୁଲିବା ଜାଗା ଦେଖାନ୍ତୁ", "ଟ୍ରିପ", "ପାଖରେ", "ଅଧା ଦିନ"),
}
for code, (wish, request, trip_word, near, half_day) in SAID.items():
    lang_packs.install(code)
    got = (NC.is_go_out_statement(wish), NC.is_go_out_statement(request), NC.classify_answer(trip_word), NC.classify_answer(near),
           NC.day_part_answer(half_day))
    check(f"{code}: wish fires, a request does not, trip / nearby / half day understood",
          got == (True, False, "trip", "nearby", "HALF"), got)
check("Hindi / English / Bengali read as before with every pack installed",
      all(NC.is_go_out_statement(p) for ps in FIRES.values() for p in ps)
      and not any(NC.is_go_out_statement(p) for ps in QUIET.values() for p in ps)
      and NC.classify_answer("aaspaas") == "nearby" and NC.classify_answer("trip") == "trip"
      and NC.day_part_answer("poora din") == "FULL",
      [p for ps in FIRES.values() for p in ps if not NC.is_go_out_statement(p)])

print("\n== 16. the LiveKit route: the same brain, the state and the draft survive across turns")
from fastapi.testclient import TestClient  # noqa: E402
import time  # noqa: E402
client = TestClient(H.app)
conv = "voice-nb-livekit"
H.seed_trips()
NC.now_ist = lambda: datetime(2026, 12, 9, 10, 30, tzinfo=IST)
OWN = H.OWNER
loc = {"lat": LOC[0], "lng": LOC[1], "accuracy_m": 50, "at": int(time.time() * 1000)}
llm("navigate", {"page": "home"})
r1 = H.post_turn(client, H.turn_body(conversation_id=conv, utterance_id="u1", text="mujhe ghoomne jaana hai")).json()
check("turn 1 (HTTP): the question; the state is in Redis", r1.get("ok") is not False and r1["reply"]["reply_text"] == "Trip pe jaana hai ya aaspaas ghoomna hai?"
      and r1["reply"]["action"] == "nearby_choice" and NC.load(R, OWN, conv) is not None, r1)
r2 = H.post_turn(client, H.turn_body(conversation_id=conv, utterance_id="u2", text="aaspaas", location=loc)).json()
d = D.load(R, OWN, conv)
check("turn 2 (a separate request): the prefilled draft is in Redis (city, today, no origin)",
      d is not None and d.nearby and (d.destination or {}).get("name") == "Bhopal" and d.start_date == d.end_date == "2026-12-09"
      and d.origin_city is None and NC.load(R, OWN, conv) is None and "Kitne bade log" in r2["reply"]["reply_text"], r2)
llm("update_trip_draft", {"adults": 2, "children": 0})
r3 = H.post_turn(client, H.turn_body(conversation_id=conv, utterance_id="u3", text="do log, koi bachcha nahi")).json()
d = D.load(R, OWN, conv)
check("turn 3: the draft kept its nearby state and asks the budget + the day part", d.nearby and d.adults == 2
      and "Poora din ya aadha din?" in r3["reply"]["reply_text"], r3)
r4 = H.post_turn(client, H.turn_body(conversation_id=conv, utterance_id="u4", text="aadha din", location=loc)).json()
check("turn 4: 'aadha din' is read by code on the LiveKit route too (HALF saved)", D.load(R, OWN, conv).day_part == "HALF", r4)
check("end_session clears the state", (lambda: (NC.save(R, OWN, conv, {"stage": NC.AWAITING_CHOICE, "asks": 1}),
                                                 agent.clear_memory(R, OWN, conv), NC.load(R, OWN, conv))[-1])() is None)

NC.now_ist = real_now
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
