"""
The device's city offered as the trip's starting city ("Aap abhi Kolkata mein hain..."), and local trips
(starting city = destination). Run from backend/: python -m tests.test_origin_current_location
No model, Google or reverse-geocode call: all three are fakes. App DB = SQLite and an in-memory Redis (tests/voice_route_harness.py).
"""
import time
import uuid
from datetime import timedelta
from unittest import mock

import tests.voice_route_harness as H  # noqa: F401  first: patches dotenv, the DB, Redis and the model

import budget_guard
import places
from redis_client import redis_conn
from trip_lifecycle import today_ist
from voice import agent, draft as D, http_guards, origin_suggest, pipeline
import openai_client

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


def hit(pid, name, lat, lng, address):
    return [{"id": pid, "place_id": pid, "name": name, "latitude": lat, "longitude": lng, "city": address}]


PLACES = {"goa": hit("ChIJgoa", "Goa", 15.29, 74.12, "Goa, India"),
          "kolkata": hit("ChIJkol", "Kolkata", 22.57, 88.36, "Kolkata, West Bengal, India"),
          "kolkata, west bengal": hit("ChIJkol", "Kolkata", 22.57, 88.36, "Kolkata, West Bengal, India"),
          "patna": hit("ChIJpat", "Patna", 25.59, 85.14, "Patna, Bihar, India"),
          "madhubani, bihar": hit("ChIJmad", "Madhubani", 26.35, 86.07, "Madhubani, Bihar, India"),
          "loha, bihar": hit("ChIJloha", "Loha", 26.43, 86.03, "Loha, Bihar, India")}
KOL_POS = (22.5726, 88.3639)
GEO = {"city": "Kolkata", "district": "Kolkata", "locality_km": 39.2, "state": "West Bengal"}
REVERSE = []


def fake_reverse(lat, lng):
    REVERSE.append((lat, lng))
    return dict(GEO)


QUEUE = []


def fake_tools(messages, tools, **kw):
    if not QUEUE:
        return {"content": "Abhi samajh nahi paaya.", "tool_calls": []}
    return {"content": None, "tool_calls": [{"name": "update_trip_draft", "arguments": QUEUE.pop(0)}]}


USER = f"usr_cur_{uuid.uuid4().hex[:6]}"
CONVS = []


def new_conv():
    CONVS.append(f"conv_cur_{uuid.uuid4().hex[:6]}")
    return CONVS[-1]


def turn(conv, text, args=None, location=KOL_POS, lang="hi"):
    QUEUE[:] = [args] if args is not None else []
    return agent.run_agent(text, lang, user_id=USER, conversation_id=conv, screen="/home", trip=None,
                           redis_conn=redis_conn, **({"origin_location": location} if location else {}))


def dr(conv):
    return D.load(redis_conn, USER, conv)


GOA = {"destination": "Goa"}
OFFER = "Aap abhi Kolkata mein hain. Kolkata se Goa jaana hai?"
ASK = D.QUESTIONS["origin_city"]["hi"]

with mock.patch.object(places, "search_places", lambda q: PLACES.get(q.strip().lower(), [])), \
        mock.patch.object(openai_client, "chat_tools", fake_tools), \
        mock.patch.object(origin_suggest, "_reverse", fake_reverse):

    print("-- asked once, set only by a yes")
    c = new_conv()
    r = turn(c, "Goa jaana hai", GOA)
    check("fresh location, no origin: the confirmation", r.reply_text.endswith(OFFER), r.reply_text)
    check("not set before the answer", dr(c).origin_city is None)
    memory = " ".join(m["content"] for m in agent.load_memory(redis_conn, USER, c))
    check("the offered city is not kept in the agent's memory", "Kolkata" not in memory, memory)
    r = turn(c, "haan")
    check("yes sets the origin", (dr(c).origin_city or {}).get("id") == "ChIJkol" and dr(c).origin_suggestion is None)
    check("the flow goes on without asking for the origin again", ASK not in r.reply_text, r.reply_text)
    r = turn(c, "Goa jaana hai, nayi trip", {**GOA, "start_new": True})
    check("never offered again in the session (new draft)", "Aap abhi" not in r.reply_text, r.reply_text)
    agent.clear_memory(redis_conn, USER, c)
    r = turn(c, "Goa jaana hai", GOA)
    check("... also after the memory and draft are cleared", "Aap abhi" not in r.reply_text, r.reply_text)

    print("-- no / something else")
    c = new_conv()
    turn(c, "Goa jaana hai", GOA)
    r = turn(c, "nahi")
    check("no: asks for the city", r.reply_text == ASK, r.reply_text)
    check("no: nothing set, the suggestion is gone", dr(c).origin_city is None and dr(c).origin_suggestion is None)
    turn(c, "Patna se", {"origin_city": "Patna"})
    check("the city said next is the origin", (dr(c).origin_city or {}).get("name") == "Patna")

    c = new_conv()
    turn(c, "Goa jaana hai", GOA)
    r = turn(c, "pata nahi")
    check("pata nahi: asks for the city", r.reply_text == ASK, r.reply_text)

    c = new_conv()
    turn(c, "Goa jaana hai", GOA)
    r = turn(c, "do log jaayenge", {"adults": 2})
    check("another answer: kept, then asks for the city", r.reply_text.endswith(tuple(D.QUESTIONS["origin_city"].values())) and dr(c).adults == 2, r.reply_text)
    check("another answer: origin not set", dr(c).origin_city is None and dr(c).origin_suggestion is None)

    c = new_conv()
    turn(c, "Goa jaana hai", GOA)
    r = turn(c, "hmm kya bola")
    check("an unclear answer: asks for the city", r.reply_text == ASK, r.reply_text)

    c = new_conv()
    turn(c, "Goa jaana hai", GOA)
    turn(c, "nahi, Patna se", {"origin_city": "Patna"})
    check("'nahi, Patna se' sets Patna", (dr(c).origin_city or {}).get("name") == "Patna")

    print("-- skipped")
    before = len(REVERSE)
    c = new_conv()
    r = turn(c, "Patna se Goa", {**GOA, "origin_city": "Patna"})
    check("origin spoken: no confirmation", "Aap abhi" not in r.reply_text and len(REVERSE) == before, r.reply_text)
    c = new_conv()
    r = turn(c, "Goa jaana hai", GOA, location=None)
    check("no / stale location: no confirmation, no lookup", "Aap abhi" not in r.reply_text and len(REVERSE) == before,
          r.reply_text)
    now_ms = time.time() * 1000
    reading = {"lat": KOL_POS[0], "lng": KOL_POS[1], "accuracy_m": 30}
    check("a reading from now is used", http_guards._parse_origin_location({**reading, "at": now_ms}) is not None)
    check("11 minutes old: not used", http_guards._parse_origin_location({**reading, "at": now_ms - 11 * 60_000}) is None)
    check("no timestamp: not used (distance questions still get it)",
          http_guards._parse_origin_location(reading) is None and http_guards._parse_location(reading) is not None)
    check("poor accuracy: not used", http_guards._parse_origin_location({**reading, "accuracy_m": 3000, "at": now_ms}) is None)
    seen = {}
    with mock.patch.object(pipeline, "run_agent", lambda *a, **k: seen.update(k) or agent.AgentResult("ok")):
        pipeline.decide_reply(pipeline.TurnContext("t", USER, "s", origin_location=KOL_POS),
                              pipeline.TurnResult("t", True, text="Goa jaana hai"))
    check("the turn passes the fresh position to the agent", seen.get("origin_location") == KOL_POS)

    print("-- same city: a local trip, no question")
    c = new_conv()
    r = turn(c, "Kolkata ghoomna hai", {"destination": "Kolkata"})
    d = dr(c)
    check("in the destination: not asked about the origin", "Aap abhi" not in r.reply_text and ASK not in r.reply_text,
          r.reply_text)
    check("in the destination: no origin stored", d.origin_city is None and d.is_local())
    r = turn(c, "nahi, Goa chalte hain", GOA)
    check("a new destination: the city is offered after all", r.reply_text.endswith(OFFER), r.reply_text)

    print("-- the city lookup")
    ref = origin_suggest.current_city(KOL_POS)
    check("a place reference with an id", ref and ref["id"] == "ChIJkol" and ref["latitude"], ref)
    village = {"city": "Loha", "district": "Madhubani", "locality_km": 3.6, "state": "Bihar"}
    ref = origin_suggest.current_city((26.43, 86.03), reverse_fn=lambda a, b: village)
    check("a village: its district", ref and ref["name"] == "Madhubani", ref)
    check("district suffix dropped", origin_suggest.candidate_names(
        {"city": "X", "district": "Bengaluru Urban", "locality_km": 2}) == ["Bengaluru"])
    check("reverse geocode failed: nothing", origin_suggest.current_city(
        KOL_POS, reverse_fn=lambda a, b: {"city": "Current Location"}) is None)
    check("a same-named place far away: nothing", origin_suggest.current_city(
        (13.0, 77.6), reverse_fn=lambda a, b: GEO) is None)

print("-- local trips reserve no travel money")
goa = {"id": "ChIJgoa", "name": "Goa", "city": "Goa", "latitude": 15.29, "longitude": 74.12}
panaji_goa = {"id": "x", "name": "Goa", "city": "Goa", "latitude": 15.49, "longitude": 73.83}
check("Goa to Goa: cheapest round trip 0", budget_guard.cheapest_round_trip(panaji_goa, goa, 2) == 0
      and budget_guard.assess_budget(20000, 3, 2, 0, panaji_goa, goa)["travelReserve"] == 0)
kol = D.place_ref(PLACES["kolkata"][0], "Kolkata")
check("Kolkata to Goa: still reserved", budget_guard.cheapest_round_trip(kol, goa, 2) > 0)
bihar = {"id": "a", "name": "Aurangabad", "city": "Aurangabad", "latitude": 24.75, "longitude": 84.37}
mh = {"id": "b", "name": "Aurangabad", "city": "Aurangabad", "latitude": 19.88, "longitude": 75.34}
check("same name, 1000 km apart: not a local trip", not budget_guard.is_local_trip(bihar, mh))

print(f"\n{sum(results)}/{len(results)} passed")
raise SystemExit(0 if all(results) else 1)
