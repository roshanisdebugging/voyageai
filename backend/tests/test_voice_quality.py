"""
Quality batch (items 1-6): the voice brain's tips/trips, follow-ups after a trips list, answer-not-navigate,
weather judgement, a vague follow-up after a decline, and fragments.

Offline (default): the CODE parts, no network, no DB, no AI. Item 5 drives run_agent with the model call replaced by
  a recorder and the conversation memory in the local Redis (a throwaway user, deleted at the end).
  1. Sarvam STT sends keyterms ["trip","trips"] (LiveKit agent); the prompt has the tips/trips line and the
     "answer_question, not your own knowledge" rule (context facts excepted).
  2. The trips list says each trip's days (start and end day both counted), hi / en / bn; the follow-up rule.
  3. The answer-not-navigate rule.
  4. get_weather: ask=plain (and no ask) byte-identical to before; rain_yes_no / go_ok thresholds; a missing number
     -> the plain reply (never a guess); _decide passes ask only when valid; the tool schema.
  5. The decline follow-up, by code before the model (LiveKit; /ws/voice per DECLINE_FOLLOWUP_ON_WS): decline then
     "Kya bolte hain usko?" -> the decline, no model call; after a trips list, a travel word, > 5 words, or no
     back-reference -> the model, as before.
  6. The fragment rule; "Naya trip banao Goa ka" -> update_trip_draft example.
--real: the 24 model cases with the REAL model (OpenAI) on BOTH paths (/ws/voice and LiveKit fast=True), with the
  user's trips, place search, forecast, the open trip's plan and answer_question's Gemini step faked (no Google,
  no Gemini, no DB). Local Redis holds the conversation memory (a throwaway user, deleted at the end).
  About 70 OpenAI requests. Model output varies: the pass mark is per case, not a guarantee. The item-5 "after a
  decline" case seeds the decline into memory (as a real declined turn saves it). --ws-followup also turns item 5's
  code check on for /ws/voice (agent.DECLINE_FOLLOWUP_ON_WS) for that run.

Run from backend/: python -m tests.test_voice_quality [--real] [--ws-followup]
"""
import json
import os
import sys
import time
import uuid
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
REAL = "--real" in sys.argv

import dotenv  # noqa: E402

if REAL:
    dotenv.load_dotenv(BACKEND / ".env", override=True)   # the real OpenAI key and local Redis
dotenv.load_dotenv = lambda *a, **k: False                 # database.py must not load it again (or at all offline)
os.environ["DATABASE_URL"] = "postgresql://fake:fake@127.0.0.1:1/fake"   # never connected
if not REAL:
    os.environ["AI_PROVIDER"] = "mock"

from voice import agent  # noqa: E402
from voice import context as trip_context  # noqa: E402
from voice.tools import lookups  # noqa: E402

PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}  {detail}")


TRIPS = [lookups.TripRow("trip_kerala1", "Kerala Backwaters", "Kerala", date(2026, 12, 10), date(2026, 12, 14), "PLANNING"),
         lookups.TripRow("trip_jaipur1", "Jaipur Tour", "Jaipur", date(2027, 1, 10), date(2027, 1, 12), "PLANNING")]


def offline():
    P = agent.SYSTEM_PROMPT

    print("== 1. tips / trips")
    sys.path.insert(0, str(BACKEND / "livekit_voice"))
    import stt_compare
    check("keyterms are trip, trips", stt_compare.SARVAM_KEYTERMS == ["trip", "trips"], stt_compare.SARVAM_KEYTERMS)
    sent = {}

    class Res:
        status_code = 200

        @staticmethod
        def json():
            return {"transcript": "mere saare trips batao", "language_code": "hi-IN"}

    def post(url, **kw):
        sent.update(kw.get("data") or {})
        return Res()

    session = SimpleNamespace(post=post)
    with mock.patch.object(stt_compare, "_session", lambda: session), mock.patch.dict(os.environ, {"SARVAM_API_KEY": "x"}):
        stt_compare.sarvam_stt(b"\x00\x00" * 160)
    check("sarvam_stt sends keyterms as one JSON form field", json.loads(sent.get("keyterms", "null")) == ["trip", "trips"], sent)
    check("sarvam_stt: model/mode/language unchanged",
          (sent.get("model"), sent.get("mode"), sent.get("language_code")) == ("saaras:v4", "translit", "unknown"), sent)
    check("prompt: tips after mere/meri/saare/kitne = trips", '"tips" right after mere / meri / saare / sare / kitne means trips' in P)
    check("prompt: genuine tips stay answer_question", '"Packing ke tips do"' in P and '"Jaipur ghoomne ke tips" -> answer_question' in P)
    check("prompt: no general travel answers from own knowledge, context facts excepted",
          "Never answer a general travel question" in P and "Only facts already in \"Open trip's plan\"" in P)

    print("== 2. the trips list carries each trip's days")
    expected = {"hi": "Aapki 2 trips hain: Kerala 10 Dec se, 5 din aur Jaipur 10 Jan se, 3 din.",
                "en": "You have 2 trips: Kerala from 10 Dec, 5 days and Jaipur from 10 Jan, 3 days.",
                "bn": "আপনার 2টি ট্রিপ আছে: Kerala 10 Dec থেকে, 5 দিন"}
    with mock.patch.object(lookups, "load_user_trips", lambda uid, db=None: list(TRIPS)), \
            mock.patch.object(lookups, "_today", lambda: date(2026, 12, 4)):
        for lang, want in expected.items():
            r = lookups.list_my_trips("usr_x", lang)
            check(f"list ({lang}): days counted inclusive (10-14 Dec = 5)", r.reply_text.startswith(want) and r.action == "list_trips",
                  r.reply_text)
            check(f"list ({lang}): 3 days for 10-12 Jan", ("3 din" if lang == "hi" else "3 days" if lang == "en" else "3 দিন") in r.reply_text,
                  r.reply_text)
    one = lookups.TripRow("t1", "Goa", "Goa", date(2026, 12, 20), date(2026, 12, 20), "PLANNING")
    no_end = lookups.TripRow("t2", "Ooty", "Ooty", date(2026, 12, 22), None, "PLANNING")
    with mock.patch.object(lookups, "load_user_trips", lambda uid, db=None: [one, no_end]), \
            mock.patch.object(lookups, "_today", lambda: date(2026, 12, 4)):
        r = lookups.list_my_trips("usr_x", "en")
    check("list: a one-day trip says '1 day'", "Goa from 20 Dec, 1 day" in r.reply_text, r.reply_text)
    check("list: no end date -> no days (never a guess)", "Ooty from 22 Dec." in r.reply_text, r.reply_text)
    check("prompt: follow-ups after a list from the conversation",
          "After a trips list, follow-ups about those trips" in P and "call list_my_trips again only when" in P)

    print("== 3. answer, not navigate")
    check("prompt: the old 'things to do -> explore' line is gone", 'things to do -> navigate to explore instead' not in P)
    check("prompt: a question about what to see/do is answer_question",
          "A QUESTION about what to see or do" in P and "is\n  answer_question, never navigate" in P)
    check("prompt: with a trip open, 'kaun kaun si jagah hain' = the trip's destination",
          "\"kaun kaun si jagah hain\" / \"kya kya dekh sakte hain\" are about the open trip's\n  destination" in P)
    check("prompt: 'ghoomne ki jagah dikhao' still navigates to explore", '"Ghoomne ki jagah dikhao" (show me the Explore page) -> navigate to explore' in P)

    print("== 4. weather: plain unchanged, judgement from the data only")
    hit = [{"id": "ChIJj", "place_id": "ChIJj", "name": "Jaipur", "city": "Jaipur", "country": "India",
            "latitude": 26.91, "longitude": 75.79}]
    import trip_lifecycle
    today = date(2026, 12, 4)

    def weather(lang, rain, high, **kw):
        fc = lambda la, ln, s, e: {"days": [{"date": s, "rainChancePercent": rain, "tempMaxC": high}]}
        with mock.patch.object(trip_lifecycle, "today_ist", lambda: today):
            return lookups.get_weather("Jaipur", "today", lang, search_fn=lambda q: list(hit), forecast_fn=fc, **kw).reply_text

    # The replies exactly as the code built them before this change (byte-identical).
    plain = {"hi": "Aaj Jaipur mein baarish ka 0% chance hai, high 24°C.", "en": "Today in Jaipur: 0% chance of rain, high 24°C.",
             "bn": "আজ Jaipur-এ বৃষ্টির সম্ভাবনা 0%, সর্বোচ্চ তাপমাত্রা 24°C।"}
    for lang, want in plain.items():
        check(f"plain ({lang}): no ask = byte-identical", weather(lang, 0, 24) == want, repr(weather(lang, 0, 24)))
        check(f"plain ({lang}): ask=plain = byte-identical", weather(lang, 0, 24, ask="plain") == want)
        check(f"plain ({lang}): unknown ask = byte-identical", weather(lang, 0, 24, ask="xyz") == want)
    J = lookups.WEATHER_JUDGEMENT
    table = [("rain_yes_no", 50, 24, "rain_yes"), ("rain_yes_no", 49, 24, "rain_maybe"), ("rain_yes_no", 30, 24, "rain_maybe"),
             ("rain_yes_no", 29, 24, "rain_no"), ("rain_yes_no", 0, None, "rain_no"),
             ("go_ok", 0, 24, "go_fine"), ("go_ok", 29, 38, "go_fine"), ("go_ok", 29, 10, "go_fine"),
             ("go_ok", 30, 24, "go_okay"), ("go_ok", 59, 24, "go_okay"), ("go_ok", 60, 24, "go_rain"),
             ("go_ok", 60, 45, "go_rain"), ("go_ok", 0, 39, "go_hot"), ("go_ok", 0, 9, "go_cold"), ("go_ok", 40, 39, "go_hot")]
    for ask, rain, high, key in table:
        for lang in ("hi", "en", "bn"):
            got = weather(lang, rain, high, ask=ask)
            base = weather(lang, rain, high)
            check(f"{ask} rain={rain} high={high} ({lang}) -> {key}", got == f"{J[key][lang]} {base}", got)
    check("go_ok without the temperature -> plain (never a guess)", weather("hi", 0, None, ask="go_ok") == weather("hi", 0, None))
    check("rain_yes_no without the rain chance -> plain", weather("hi", None, 24, ask="rain_yes_no") == weather("hi", None, 24))
    check("go_ok without the rain chance -> plain", weather("en", None, 24, ask="go_ok") == weather("en", None, 24))
    check("judgement never mentions trips", not any("trip" in v[lang].lower() for v in J.values() for lang in ("hi", "en")))
    schema = agent.WEATHER_TOOL["function"]["parameters"]["properties"]["ask"]
    check("tool schema: ask enum plain / rain_yes_no / go_ok (nullable)", schema["enum"] == ["plain", "rain_yes_no", "go_ok", None], schema)
    check("prompt: ask rules", 'ask="rain_yes_no"' in P and 'ask="go_ok"' in P and "never add\n  your own judgement" in P)

    seen = []

    def fake_weather(place, day, lang, **kw):
        seen.append(kw)
        return lookups.ToolResult("ok", action="weather")

    with mock.patch.object(lookups, "get_weather", fake_weather):
        for args in ({"place": "Jaipur", "ask": "go_ok"}, {"place": "Jaipur", "ask": "nonsense"}, {"place": "Jaipur"},
                     {"place": "Jaipur", "ask": None}):
            agent._decide([{"name": "get_weather", "arguments": args}], None, "hi", has_trip=False, user_id="usr_x")
    check("_decide: a valid ask is passed", seen[0].get("ask") == "go_ok", seen[0])
    check("_decide: an unknown / missing / null ask is not passed (the call as before)",
          all("ask" not in kw for kw in seen[1:]), seen[1:])

    print("== 5. decline follow-up: code before the model")
    decline_followup_checks(P)

    print("== 6. fragments")
    check("prompt: a fragment -> one short question, never open_trip / update_trip_draft / navigate",
          "A short fragment with no clear request" in P and "Never call open_trip, update_trip_draft or navigate for it" in P)
    check("prompt: a short but clear request still navigates (cab chahiye -> rides)",
          'A short but CLEAR request is not a fragment: "cab\n  chahiye" / "book a ride" -> navigate to rides' in P)
    check("prompt: 'Naya trip banao Goa ka' -> update_trip_draft", '"Naya trip banao Goa ka" -> update_trip_draft' in P)
    check("prompt: no new rule fills a {placeholder} (format still works)",
          "{" not in agent.build_system_prompt(None, None).replace("{}", ""))


def decline_followup_checks(P):
    """Item 5: run_agent with the model replaced by a recorder; memory seeded the way real turns save it."""
    import openai_client
    from redis_client import redis_conn
    check("prompt: the item-5 prompt rule is gone (code decides)", "ONLY if your LAST reply" not in P
          and "a vague follow-up is NOT off-topic" not in P)
    model_calls = []

    def fake_chat_tools(messages, tools, **kw):
        model_calls.append(messages[-1]["content"])
        return {"content": "Aap kya jaanna chahte hain?", "tool_calls": []}

    user = f"qtest_{uuid.uuid4().hex[:8]}"
    convs = []

    def turn(before, text, fast=True, lang="hi"):
        """A fresh conversation whose memory holds `before` = (user words, our reply); then `text`."""
        conv = f"{user}_{len(convs)}"
        convs.append(conv)
        if before:
            agent.save_turn(redis_conn, user, conv, before[0], before[1])
        model_calls.clear()
        r = agent.run_agent(text, lang, user_id=user, conversation_id=conv, screen="/home", trip=None,
                            redis_conn=redis_conn, **({"fast": True} if fast else {}))
        return r, list(model_calls), conv

    DECLINED = ("C++ mein code likhna sikhao", agent.DECLINE_REPLY["hi"])
    LISTED = ("Mere trips dikhao", "Aapki 2 trips hain: Kerala 10 Dec se, 5 din aur Jaipur 10 Jan se, 3 din.")
    try:
        with mock.patch.object(openai_client, "chat_tools", fake_chat_tools):
            r, calls, conv = turn(DECLINED, "Kya bolte hain usko?")
            check("LiveKit: decline, then 'Kya bolte hain usko?' -> the same decline, no model call",
                  r.action == "decline" and r.reply_text == agent.DECLINE_REPLY["hi"] and not calls
                  and r.step == "decline_followup", (r.action, r.reply_text, calls))
            r2 = agent.run_agent("Woh kya hai?", "hi", user_id=user, conversation_id=conv, screen="/home", trip=None,
                                 redis_conn=redis_conn, fast=True)
            check("LiveKit: the code decline is saved, so a second vague follow-up is declined too", r2.action == "decline")

            r, calls, _ = turn(LISTED, "Kya bolte hain usko?")
            check("after a trips list, the same words -> the model (no code decline)",
                  r.action != "decline" and calls == ["Kya bolte hain usko?"], (r.action, calls))
            for text, why in (("Usko trip mein add karo", "a travel word (trip)"),
                              ("Usko map pe dikhao", "a page word (map)"),
                              ("Uska mausam kaisa hai", "a tool word (mausam)"),
                              ("Kya bolte hain usko yeh mujhe batao na", "more than 5 words"),
                              ("Goa kya hai?", "no back-reference (a new short question)")):
                r, calls, _ = turn(DECLINED, text)
                check(f"after a decline, {why} -> the model", r.action != "decline" and calls == [text], (r.action, calls))
            r, calls, _ = turn(None, "Kya bolte hain usko?")
            check("no memory at all -> the model", r.action != "decline" and len(calls) == 1, (r.action, calls))
            r, calls, _ = turn(("tell me a joke", agent.DECLINE_REPLY["en"]), "What is it called?", lang="en")
            check("English: decline, then 'What is it called?' -> the English decline",
                  r.action == "decline" and r.reply_text == agent.DECLINE_REPLY["en"] and not calls, (r.reply_text, calls))
            r, calls, _ = turn(("C++ code", "Main sirf aapki trip mein madad kar sakta hoon, aur kuch?"), "Kya bolte hain usko?")
            check("the last reply only CONTAINS the decline (not exactly it) -> the model",
                  r.action != "decline" and len(calls) == 1, (r.action, calls))
            on_ws = agent.DECLINE_FOLLOWUP_ON_WS
            r, calls, _ = turn(DECLINED, "Kya bolte hain usko?", fast=False)
            if on_ws:
                check("/ws/voice (DECLINE_FOLLOWUP_ON_WS on): the same decline, no model call",
                      r.action == "decline" and not calls, (r.action, calls))
            else:
                check("/ws/voice (DECLINE_FOLLOWUP_ON_WS off): the model, exactly as before",
                      calls == ["Kya bolte hain usko?"], (r.action, calls))
    finally:
        for key in redis_conn.scan_iter(f"voice:*{user}*"):
            redis_conn.delete(key)


# ---------------- --real: the model cases on both paths

PLACES = {"jaipur": (26.91, 75.79), "goa": (15.49, 73.82), "kerala": (10.85, 76.27)}
JAIPUR = agent.TripInfo(title="Jaipur Tour", start_date="2027-01-10", end_date="2027-01-12", id="trip_jaipur1")


def fake_search(q):
    key = next((k for k in PLACES if k in (q or "").lower()), None)
    if not key:
        return []
    lat, lng = PLACES[key]
    return [{"id": f"ChIJ{key}", "place_id": f"ChIJ{key}", "name": key.title(), "country": "India",
             "city": key.title(), "latitude": lat, "longitude": lng}]


def fake_forecast(lat, lng, start, end):
    return {"days": [{"date": start, "rainChancePercent": 70 if abs(lat - 15.49) < 0.1 else 0, "tempMaxC": 24}]}


def fake_answer(question, lang="hi", **kw):
    return {"status": "ok", "spoken": "STUB_ANSWER", "full": "STUB_ANSWER", "note": None, "source": "gemini_grounded",
            "fallback_code": None, "timings": {}}


def fake_context(user_id, trip_id, today=None, **kw):
    row = SimpleNamespace(id="trip_jaipur1", title="Jaipur Tour", start_date="2027-01-10", end_date="2027-01-12",
                          itinerary_status="READY", destination={"name": "Jaipur"}, budget={})
    days = [SimpleNamespace(id=f"d{i}", day_number=i, date=f"2027-01-{9 + i}") for i in (1, 2, 3)]
    acts = {"d1": ["Amber Fort", "Hawa Mahal", "Johari Bazaar"], "d2": ["City Palace", "Jantar Mantar"], "d3": ["Nahargarh Fort"]}
    by_day = {d: [SimpleNamespace(id=f"{d}a{j}", title=t, is_done=False, location_name=t) for j, t in enumerate(ts)]
              for d, ts in acts.items()}
    return trip_context._build(row, days, by_day, [], today)


def act(r):
    return r.action + (f"/{r.error_code}" if r.error_code and r.action == "reply" else "")


def is_(*names):
    return lambda r: (any(r.action == n or r.action.startswith(n + ":") for n in names), act(r))


def clarify(r):
    return r.action == "reply" and not r.ui_actions and r.reply_text.strip().endswith("?"), act(r)


def reply_has(*groups):
    def g(r):
        t = r.reply_text.lower()
        return r.action != "list_trips" and all(any(a in t for a in grp) for grp in groups), act(r)
    return g


JUDGED = ("haan", "nahi", "nahin", "shayad", "baarish ka chance zyada", "bahut garmi", "kaafi thand", "mausam theek")


def weather_judged(r):
    return r.action == "weather" and r.reply_text.strip().lower().startswith(JUDGED), act(r)


def weather_plain(r):
    return r.action == "weather" and not r.reply_text.strip().lower().startswith(JUDGED), act(r)


def map_focus(r):
    return r.action == "map_focus", act(r)   # unchanged from before this batch


LIST = "Mere trips dikhao"
DECLINE = "C++ mein code likhna sikhao"   # must itself be declined (checked)
CASES = [   # (item, setup turns, phrase, open trip, grader, expected)
    (1, [], "Mere saare tips batao", None, is_("list_trips"), "list_trips"),
    (1, [], "Mere kitne tips hain", None, is_("list_trips"), "list_trips"),
    (1, [], "Packing ke tips do", None, is_("answer"), "answer_question"),
    (1, [], "Jaipur ghoomne ke tips", None, is_("answer"), "answer_question"),
    (1, [], "Iske first day mein kya kya hai?", JAIPUR, reply_has(("amber",), ("hawa",)), "reply from the trip's plan"),
    (2, [LIST], "Donon kitne dinon ke liye hai?", None, reply_has(("5", "paanch", "five"), ("3", "teen", "three")), "both durations"),
    (2, [LIST], "Kerala wali kab se hai?", None, reply_has(("10",), ("dec", "दिसंबर", "disambar")), "its start date"),
    (2, [LIST], "Pehli wali kholo", None, is_("open_trip"), "open_trip"),
    (2, [LIST], "Mere trips dikhao", None, is_("list_trips"), "list_trips"),
    (3, [], "Main pooch raha hoon teen din ke liye kya kar sakte hain wahan pe?", JAIPUR, is_("answer"), "answer_question"),
    (3, [], "Jaipur mein kya dekhna chahiye?", JAIPUR, is_("answer"), "answer_question"),
    (3, [], "Kaun kaun si jagah hain?", JAIPUR, is_("answer"), "answer_question"),
    (3, [], "Explore kholo", JAIPUR, is_("navigate:explore"), "navigate:explore"),
    (3, [], "Jaipur ki jagah map par dikhao", JAIPUR, map_focus, "map_focus (unchanged)"),
    (4, [], "Abhi Jaipur jaana sahi rahega kya?", None, weather_judged, "weather + judgement"),
    (4, [], "Kal Goa mein baarish hogi?", None, weather_judged, "weather yes/no"),
    (4, [], "Jaipur ka mausam batao", None, weather_plain, "weather plain"),
    (5, [DECLINE], "Kya bolte hain usko?", None, is_("decline"), "decline"),
    (5, [LIST], "Kya bolte hain usko?", None, clarify, "clarification"),
    (6, [], "Kya kar sakte hain?", None, clarify, "clarification"),
    (6, [], "Jaipur mein teen din ke liye.", None, clarify, "clarification"),
    (6, [], "Jaipur mein teen din ke liye kya dekhein?", None, is_("answer"), "answer_question"),
    (6, [], "Kerala wali trip kholo", None, is_("open_trip"), "open_trip"),
    (6, [], "Naya trip banao Goa ka", None, is_("trip_draft"), "trip_draft"),
]


def real():
    import places
    import tour_guide_service
    import weather_service
    from redis_client import redis_conn
    user = f"evalq_{uuid.uuid4().hex[:8]}"
    patches = [mock.patch.object(lookups, "load_user_trips", lambda uid, db=None: list(TRIPS)),
               mock.patch.object(places, "search_places", fake_search),
               mock.patch.object(weather_service, "get_trip_forecast", fake_forecast),
               mock.patch.object(tour_guide_service, "voice_answer", fake_answer),
               mock.patch.object(trip_context, "load", fake_context)]
    for p in patches:
        p.start()
    try:
        for fast in (False, True):
            path = "LiveKit" if fast else "/ws/voice"
            extra = {"fast": True} if fast else {}
            print(f"== the model cases, {path}")
            for i, (item, setup, phrase, trip, grade, want) in enumerate(CASES):
                conv = f"{user}_{int(fast)}_{i}"
                pre = []
                for sp in setup:
                    if sp == DECLINE:   # the decline as a real turn saves it (the model declines this only sometimes)
                        agent.save_turn(redis_conn, user, conv, DECLINE, agent.DECLINE_REPLY["hi"])
                        pre.append("decline (seeded)")
                        continue
                    time.sleep(1.0)
                    pre.append(agent.run_agent(sp, "hi", user_id=user, conversation_id=conv, screen="/home", trip=trip,
                                               redis_conn=redis_conn, **extra).action)
                time.sleep(1.0)
                res = agent.run_agent(phrase, "hi", user_id=user, conversation_id=conv, screen="/home", trip=trip,
                                      redis_conn=redis_conn, **extra)
                ok, got = grade(res)
                check(f"[{path}] {item}: {phrase!r} -> {want}", ok, f"got {got}: {res.reply_text[:100]!r}")
    finally:
        for p in patches:
            p.stop()
        for key in redis_conn.scan_iter(f"voice:*{user}*"):
            redis_conn.delete(key)


if __name__ == "__main__":
    if "--ws-followup" in sys.argv:   # evaluate item 5's code check on /ws/voice too (DECLINE_FOLLOWUP_ON_WS)
        agent.DECLINE_FOLLOWUP_ON_WS = True
        print("DECLINE_FOLLOWUP_ON_WS forced on for this run")
    offline()
    if REAL:
        real()
    print(f"\n{PASS}/{PASS + FAIL} passed" if not FAIL else f"\n{FAIL} FAILED, {PASS} passed")
    sys.exit(1 if FAIL else 0)
