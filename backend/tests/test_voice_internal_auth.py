"""
Item 0 (quality batch): /internal/voice/* refuses an unauthenticated request BEFORE any work.

In /internal/voice/turn, _require_agent (AGENT_INTERNAL_SECRET, compared in constant time; proxy headers refused)
runs before _start_prefetch: a refused request starts no trip prefetch, no rate-limit check and no DB statement.
No real DB, no Redis, no AI: brain_route's router alone on a FastAPI app, the DB swapped for SQLite (statements
counted), the work functions replaced by recorders.

Run from backend/: python -m tests.test_voice_internal_auth
"""
import inspect
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import dotenv  # noqa: E402

dotenv.load_dotenv = lambda *a, **k: False   # never the real .env (database.py loads it at import)
os.environ["DATABASE_URL"] = "postgresql://fake:fake@127.0.0.1:1/fake"   # never connected: swapped below
os.environ["LIVEKIT_FAST"] = "1"
os.environ.pop("AGENT_INTERNAL_SECRET", None)

from sqlalchemy import create_engine, event  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import database  # noqa: E402

database.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)
statements = []
event.listen(database.engine, "before_cursor_execute", lambda *a, **k: statements.append(1))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from livekit_voice import brain_route  # noqa: E402

PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}  {detail}")


calls = []


def fake_prefetch(trip_id, user_id):
    calls.append("prefetch")
    from concurrent.futures import Future
    a, b = Future(), Future()
    a.set_result(None)
    b.set_result(None)
    return a, b


async def fake_limits(user_id):
    calls.append("limits")
    return "rate_limited"   # stops the turn right after the checks (no brain call)


brain_route._start_prefetch = fake_prefetch
brain_route._check_rate_limits = fake_limits

app = FastAPI()
app.include_router(brain_route.router)
SECRET = "test-secret-not-real"
TURN = {"user_id": "usr_auth_test", "conversation_id": "voice-auth-test", "utterance_id": "utt-001",
        "text": "hello", "trip_id": "trip_abc"}


def turn(client, headers):
    calls.clear()
    statements.clear()
    return client.post("/internal/voice/turn", json=TURN, headers=headers)


print("== the order in the source: _require_agent before _start_prefetch")
# The route hands over to run_voice_turn (shared with the text route): read its body where the route calls it.
src = inspect.getsource(brain_route.voice_turn)
assert src.count("run_voice_turn(") == 1, src
src = src.replace("run_voice_turn(", inspect.getsource(brain_route.run_voice_turn), 1)
check("voice_turn: _require_agent comes first", src.index("_require_agent(") < src.index("_start_prefetch("))
check("voice_turn: and before the rate limits", src.index("_require_agent(") < src.index("_check_rate_limits("))

with TestClient(app) as client:
    print("== AGENT_INTERNAL_SECRET unset -> 503, no work")
    r = turn(client, {"x-agent-secret": SECRET})
    check("unset secret: 503", r.status_code == 503, r.status_code)
    check("unset secret: no prefetch, no limits, no DB", not calls and not statements, (calls, len(statements)))

    os.environ["AGENT_INTERNAL_SECRET"] = SECRET
    cases = [
        ("no secret header", {}, 403),
        ("wrong secret", {"x-agent-secret": "wrong"}, 403),
        ("empty secret", {"x-agent-secret": ""}, 403),
        ("right secret + X-Forwarded-For", {"x-agent-secret": SECRET, "x-forwarded-for": "1.2.3.4"}, 404),
        ("right secret + X-Real-IP", {"x-agent-secret": SECRET, "x-real-ip": "1.2.3.4"}, 404),
        ("right secret + Forwarded", {"x-agent-secret": SECRET, "forwarded": "for=1.2.3.4"}, 404),
    ]
    print("== refused requests: the status, and no prefetch / rate limit / DB statement")
    for name, headers, status in cases:
        r = turn(client, headers)
        check(f"{name}: {status}", r.status_code == status, r.status_code)
        check(f"{name}: no prefetch, no limits, no DB", not calls and not statements, (calls, len(statements)))

    print("== the other internal routes refuse without the secret too")
    for path, body in (("/internal/voice/control", {"user_id": "u", "conversation_id": "c", "kind": "cancel"}),
                       ("/internal/voice/warm", {}),
                       ("/internal/voice/end", {"user_id": "u", "conversation_id": "c"})):
        statements.clear()
        r = client.post(path, json=body)
        check(f"{path}: no secret -> 403, no DB", r.status_code == 403 and not statements, (r.status_code, len(statements)))

    print("== control: the right secret, no proxy headers -> the work starts (prefetch, then the limits)")
    r = turn(client, {"x-agent-secret": SECRET})
    check("accepted: 200 (stopped by the faked rate limit)", r.status_code == 200 and r.json().get("error") == "rate_limited",
          (r.status_code, r.text[:120]))
    check("accepted: prefetch started, then the limits", calls == ["prefetch", "limits"], calls)

os.environ.pop("AGENT_INTERNAL_SECRET", None)
print(f"\n{PASS}/{PASS + FAIL} passed" if not FAIL else f"\n{FAIL} FAILED, {PASS} passed")
sys.exit(1 if FAIL else 0)
