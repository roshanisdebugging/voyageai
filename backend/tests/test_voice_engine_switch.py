"""Step 10, the mic switch: GET /api/voice/engine and the token route's MIC_OPTION kill switch.

  python -m tests.test_voice_engine_switch

Offline: SQLite, a fake Redis, a fake login (tests/voice_route_harness.py); never the real .env, DB or Redis.
Checks every combination of MIC_OPTION x allowlisted x LiveKit configured, that the answer reveals nothing else,
the login / rate-limit / Redis-down statuses, and that POST /api/voice/token obeys MIC_OPTION.
"""
import itertools
import os

from tests import voice_route_harness as h  # noqa: F401  (first: patches dotenv and the DB)

from fastapi import FastAPI, Header, HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import rate_limiter  # noqa: E402
from livekit_voice import token_route  # noqa: E402

fails = total = 0
USER, OTHER = "usr_mic_allowed", "usr_mic_not_allowed"
SETTINGS = ("MIC_OPTION", "LIVEKIT_VOICE_ALLOWED_USERS", "LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET",
            "AGENT_INTERNAL_SECRET")
FAKE = {"LIVEKIT_URL": "wss://example.invalid", "LIVEKIT_API_KEY": "APIfakekey123",
        "LIVEKIT_API_SECRET": "fake-livekit-secret-value-0123456789", "AGENT_INTERNAL_SECRET": "fake-agent-secret"}


def check(cond, msg, detail=""):
    global fails, total
    total += 1
    fails += 0 if cond else 1
    print(("PASS " if cond else "FAIL ") + msg + (f"  [{detail}]" if detail and not cond else ""))


def fake_user(x_test_user: str = Header(default="")):
    """The login: the X-Test-User header (missing = not logged in, 401 as get_current_user)."""
    if not x_test_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return SimpleNamespace(id=x_test_user)


LIMIT = {"result": None, "raise": False, "calls": []}


def fake_limit(redis_conn, bucket, subject, limit, window_seconds=60):
    LIMIT["calls"].append((bucket, subject, limit))
    if LIMIT["raise"]:
        raise ConnectionError("redis down")
    return LIMIT["result"]


rate_limiter.check_ws_rate_limit_sync = fake_limit
app = FastAPI()
app.include_router(token_route.build_token_router(fake_user))


def env(**values):
    for name in SETTINGS:
        os.environ.pop(name, None)
    for name, value in values.items():
        if value is not None:
            os.environ[name] = value


def engine(c, user=USER):
    return c.get("/api/voice/engine", headers={"X-Test-User": user} if user else {})


def main():
    with TestClient(app) as c:
        print("1. the grid: MIC_OPTION x allowlisted x LiveKit configured -> livekit only when all three hold")
        options = {"livekit": True, " LiveKit ": True, "normal": False, None: False, "yes": False, "": False}
        allow = {"allowlisted": f"usr_x, {USER} ,usr_y", "not on the list": "usr_x,usr_y", "empty list": "",
                 "unset": None}
        configs = {"configured": dict(FAKE), "no LIVEKIT_URL": {**FAKE, "LIVEKIT_URL": None},
                   "no API key": {**FAKE, "LIVEKIT_API_KEY": None}, "no API secret": {**FAKE, "LIVEKIT_API_SECRET": None},
                   "no AGENT_INTERNAL_SECRET": {**FAKE, "AGENT_INTERNAL_SECRET": None},
                   "blank AGENT_INTERNAL_SECRET": {**FAKE, "AGENT_INTERNAL_SECRET": "  "}}
        wrong = []
        for (opt, opt_on), (aname, avalue), (cname, cvalues) in itertools.product(options.items(), allow.items(),
                                                                                    configs.items()):
            env(MIC_OPTION=opt, LIVEKIT_VOICE_ALLOWED_USERS=avalue, **cvalues)
            r = engine(c)
            want = "livekit" if (opt_on and aname == "allowlisted" and cname == "configured") else "normal"
            if r.status_code != 200 or r.json() != {"engine": want}:
                wrong.append((opt, aname, cname, r.status_code, r.text[:60]))
        n = len(options) * len(allow) * len(configs)
        check(not wrong, f"{n} combinations, each answer right", wrong[:5])

        print("2. the answer reveals nothing else")
        env(MIC_OPTION="livekit", LIVEKIT_VOICE_ALLOWED_USERS=f"{USER},usr_secret_other", **FAKE)
        for user, want in ((USER, "livekit"), (OTHER, "normal")):
            r = engine(c, user)
            body = r.text
            check(r.json() == {"engine": want} and not any(v in body for v in list(FAKE.values()) + ["usr_secret_other",
                                                                                                   USER]),
                  f"{want}: exactly one key; no key, URL, secret or user id in it", body)

        print("3. login, rate limit, Redis down (fails closed: the page then uses normal)")
        check(engine(c, None).status_code == 401, "not logged in -> 401")
        LIMIT["calls"].clear()
        engine(c)
        check(LIMIT["calls"] == [("voice_engine", USER, token_route.ENGINE_PER_MINUTE)],
              f"limited per user ({token_route.ENGINE_PER_MINUTE} a minute, bucket voice_engine)", LIMIT["calls"])
        LIMIT["result"] = 12
        check(engine(c).status_code == 429, "over the limit -> 429")
        LIMIT["result"], LIMIT["raise"] = None, True
        check(engine(c).status_code == 503, "Redis down -> 503")
        LIMIT["raise"] = False

        print("4. POST /api/voice/token obeys MIC_OPTION (the kill switch); otherwise as before")
        def token(user=USER):
            return c.post("/api/voice/token", headers={"X-Test-User": user}, json={})
        for opt in ("normal", None, "yes"):
            env(MIC_OPTION=opt, LIVEKIT_VOICE_ALLOWED_USERS=USER, **FAKE)
            r = token()
            check(r.status_code == 403, f"MIC_OPTION={opt!r}: an allowlisted user gets 403", r.status_code)
        env(MIC_OPTION="livekit", LIVEKIT_VOICE_ALLOWED_USERS=USER, **FAKE)
        r = token()
        body = r.json() if r.status_code == 200 else {}
        check(r.status_code == 200 and body.get("url") == FAKE["LIVEKIT_URL"] and body.get("token")
              and body.get("room", "").startswith("voice-"), "MIC_OPTION=livekit, allowlisted: a token", r.text[:80])
        check(token(OTHER).status_code == 403, "MIC_OPTION=livekit, not allowlisted: 403")
        env(MIC_OPTION="livekit", LIVEKIT_VOICE_ALLOWED_USERS=USER, **{**FAKE, "LIVEKIT_API_SECRET": None})
        check(token().status_code == 503, "LiveKit keys missing: 503 (as before)")
        env(MIC_OPTION="livekit", LIVEKIT_VOICE_ALLOWED_USERS=USER, **FAKE)
        LIMIT["result"] = 30
        check(token().status_code == 429, "token rate limit: 429 (as before)")
        LIMIT["result"] = None

    env()
    print(f"\n{total - fails}/{total} passed")
    return fails


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
