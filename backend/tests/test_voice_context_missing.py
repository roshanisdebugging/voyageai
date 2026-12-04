"""
Step 9 item 3: the context of a LiveKit turn (screen, location, screen_place, voice_language, trip) can be missing
or wrong, and nothing breaks.

The REAL route (/internal/voice/turn) and the REAL brain (pipeline.decide_reply -> run_agent), with a SQLite DB
holding two users' trips; only the LLM (a plain answer), Redis (in memory) and the rate limits are faked. A recorder
around decide_reply keeps the TurnContext the brain got, so each case checks both "200 + a reply" and what reached
the brain:
  full context (baseline) | each field left out | all left out | all explicitly null | a foreign trip id (another
  user's: no trip, and its title never reaches the LLM) | a location outside India (dropped) | an unknown trip id.
The agent side (a turn before any voice_context message) is in livekit_voice/test_agent_hardening.py.

Run from backend/: python -m tests.test_voice_context_missing
"""
import sys

from tests import voice_route_harness as H  # noqa: E402  (first: patches .env, DB, Redis and the LLM)

PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}  {detail}")


seen = []
_real_decide = H.brain_route.pipeline.decide_reply


def recording_decide(ctx, result):
    seen.append(ctx)
    return _real_decide(ctx, result)


H.brain_route.pipeline.decide_reply = recording_decide
H.LLM["fn"] = lambda messages: {"content": "Theek hai, batati hoon.", "tool_calls": []}
H.seed_trips()

PLACE_ID = "ChIJctxTestPlace"
FULL = {"trip_id": H.OWN_TRIP, "screen": f"/details/{PLACE_ID}",
        "location": {"lat": 26.9124, "lng": 75.7873, "accuracy_m": 25},        # Jaipur
        "screen_place": {"place_id": PLACE_ID, "name": "Hawa Mahal", "address": "Jaipur"},
        "voice_language": "en"}


def llm_text() -> str:
    return " ".join(str(m.get("content") or "") for m in (H.LLM["last"] or []))


def run(client, label, **fields):
    """One turn; returns (status, body, the ctx the brain got or None, the LLM prompt text)."""
    seen.clear()
    H.LLM["last"] = None
    r = H.post_turn(client, H.turn_body(conversation_id=f"voice-ctx-{len(label)}-{abs(hash(label)) % 10**6}",
                                        **fields))
    body = r.json() if r.status_code == 200 else {"raw": r.text[:300]}
    return r.status_code, body, (seen[-1] if seen else None), llm_text()


def ok(status, body):
    return status == 200 and body.get("ok") is True and bool((body.get("reply") or {}).get("reply_text"))


with H.TestClient(H.app) as client:
    print("== full context (baseline): every field reaches the brain")
    st, body, ctx, prompt = run(client, "full", **FULL)
    check("200, ok, a reply", ok(st, body), body)
    check("trip: the user's own trip", ctx and ctx.trip and ctx.trip.id == H.OWN_TRIP, ctx and ctx.trip)
    check("screen", ctx and ctx.screen == FULL["screen"], ctx and ctx.screen)
    check("location (India, 25 m)", ctx and ctx.location is not None, ctx and ctx.location)
    check("screen_place (on its /details page)", ctx and ctx.screen_place and
          ctx.screen_place.get("place_id") == PLACE_ID, ctx and ctx.screen_place)
    check("voice_language en", ctx and ctx.language == "en", ctx and ctx.language)
    check("the trip's title reached the LLM", "Jaipur trip" in prompt, prompt[:200])

    print("== each field left out: 200 + a reply, that field empty, the others still there")
    for field in ("screen", "location", "screen_place", "voice_language", "trip_id"):
        fields = {**FULL, field: ...}
        st, body, ctx, prompt = run(client, f"no-{field}", **fields)
        check(f"no {field}: 200, ok, a reply", ok(st, body), body)
        if ctx is None:
            check(f"no {field}: the brain ran", False)
            continue
        got = {"screen": ctx.screen, "location": ctx.location, "screen_place": ctx.screen_place,
               "voice_language": ctx.language, "trip_id": ctx.trip}
        empty = got[field] in (None, "auto") if field == "voice_language" else got[field] is None
        check(f"no {field}: it is empty in the brain's context", empty, got[field])
        others = {k: v for k, v in got.items() if k != field and not (field == "screen" and k == "screen_place")}
        check(f"no {field}: the others are still set" + (" (screen_place needs its screen: dropped too)"
                                                          if field == "screen" else ""),
              all(v not in (None, "auto") for v in others.values()), others)
        if field == "screen":
            check("no screen: screen_place dropped (it is only trusted on its own /details page)",
                  ctx.screen_place is None, ctx.screen_place)

    print("== all left out, and all explicitly null")
    for label, fields in (("all left out", {}), ("all null", {k: None for k in FULL})):
        st, body, ctx, prompt = run(client, label, **fields)
        check(f"{label}: 200, ok, a reply", ok(st, body), body)
        check(f"{label}: no trip, screen, location or place; language auto", ctx and ctx.trip is None and
              ctx.screen is None and ctx.location is None and ctx.screen_place is None and
              ctx.language in (None, "auto"), ctx and vars(ctx))

    print("== a foreign trip id (another user's trip)")
    st, body, ctx, prompt = run(client, "foreign", **{**FULL, "trip_id": H.FOREIGN_TRIP})
    check("200, ok, a reply", ok(st, body), body)
    check("no trip in the brain's context", ctx and ctx.trip is None, ctx and ctx.trip)
    check("the other user's trip title never reaches the LLM", "Goa trip" not in prompt, prompt[:300])
    check("the reply doesn't name it either", "Goa" not in (body.get("reply") or {}).get("reply_text", ""))

    print("== the same with LIVEKIT_FAST=0 (the other ownership-check path)")
    import os
    os.environ["LIVEKIT_FAST"] = "0"
    try:
        st, body, ctx, prompt = run(client, "foreign-slow", **{**FULL, "trip_id": H.FOREIGN_TRIP})
        check("fast off, foreign trip: 200, a reply, no trip, title not in the prompt",
              ok(st, body) and ctx and ctx.trip is None and "Goa trip" not in prompt, (body, ctx and ctx.trip))
        st, body, ctx, prompt = run(client, "all-missing-slow")
        check("fast off, all left out: 200, a reply", ok(st, body) and ctx and ctx.trip is None, body)
        st, body, ctx, prompt = run(client, "own-slow", **FULL)
        check("fast off, own trip: reaches the brain", ok(st, body) and ctx and ctx.trip and
              ctx.trip.id == H.OWN_TRIP, ctx and ctx.trip)
    finally:
        os.environ["LIVEKIT_FAST"] = "1"

    print("== an unknown trip id")
    st, body, ctx, prompt = run(client, "unknown", **{**FULL, "trip_id": "trip_does_not_exist"})
    check("200, ok, a reply; no trip", ok(st, body) and ctx and ctx.trip is None, (body, ctx and ctx.trip))

    print("== a location outside India")
    for label, loc in (("London", {"lat": 51.5074, "lng": -0.1278, "accuracy_m": 20}),
                       ("Jaipur but 5 km accuracy", {"lat": 26.9124, "lng": 75.7873, "accuracy_m": 5000}),
                       ("not numbers", {"lat": "x", "lng": None, "accuracy_m": 10})):
        st, body, ctx, prompt = run(client, f"loc-{label}", **{**FULL, "location": loc})
        check(f"{label}: 200, ok, a reply; location dropped", ok(st, body) and ctx and ctx.location is None,
              (st, body.get("raw"), ctx and ctx.location))

print("\n(unknown Redis commands used by the brain: %s)" % (sorted(set(H.fake_redis.unknown)) or "none"))
print(f"\n{PASS}/{PASS + FAIL} passed" if not FAIL else f"\n{FAIL} FAILED, {PASS} passed")
sys.exit(1 if FAIL else 0)
