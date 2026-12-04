"""Shared set-up for tests that drive the LiveKit brain route (/internal/voice/turn) with the REAL brain
(pipeline.decide_reply -> voice.agent.run_agent): an in-memory SQLite DB with real users and trips, a small
in-memory Redis, rate limits / demo minutes off, and the LLM replaced by a function the test sets.
Never the real .env, DB, Redis or any AI. Import this module FIRST (it patches dotenv and the DB at import).
"""
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import dotenv  # noqa: E402

dotenv.load_dotenv = lambda *a, **k: False   # never the real .env (database.py loads it at import)
os.environ["DATABASE_URL"] = "postgresql://fake:fake@127.0.0.1:1/fake"   # never connected: swapped below
os.environ.setdefault("LIVEKIT_FAST", "1")
SECRET = "test-secret-not-real"
os.environ["AGENT_INTERNAL_SECRET"] = SECRET
for name in ("VOICE_DEBUG_STORE", "VOICE_DEBUG_DATABASE_URL", "VOICE_LOG_TRANSCRIPTS"):
    os.environ.pop(name, None)

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import database  # noqa: E402

database.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import models_db  # noqa: E402,F401  (registers the tables on Base: auth_users, ...)
import models_trip  # noqa: E402,F401
import models_itinerary  # noqa: E402,F401
import models_place  # noqa: E402,F401
from models_trip import TripModel  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

import redis as redis_lib  # noqa: E402

import redis_client  # noqa: E402


class FakeRedis:
    """What the voice brain uses: get / set / setex / delete / expire / exists / incr, and pipeline() with watch /
    multi / execute. Any other command is recorded in .unknown (and returns None) so a test can see it."""

    def __init__(self):
        self.data, self.version, self.unknown = {}, {}, []

    def get(self, key):
        v = self.data.get(key)
        return v.encode() if isinstance(v, str) else v

    def set(self, key, value, *a, **k):
        if k.get("nx") and key in self.data:
            return None
        self.data[key] = value if isinstance(value, (bytes, str)) else str(value)
        self.version[key] = self.version.get(key, 0) + 1
        return True

    def setex(self, key, ttl, value):
        return self.set(key, value)

    def delete(self, *keys):
        for key in keys:
            self.data.pop(key, None)
        return len(keys)

    def expire(self, *a, **k):
        return True

    def exists(self, key):
        return int(key in self.data)

    def incr(self, key, amount=1):
        n = int(self.data.get(key) or 0) + amount
        self.data[key] = str(n)
        return n

    def ping(self):
        return True

    def pipeline(self, *a, **k):
        return FakePipe(self)

    def __getattr__(self, name):
        def unknown(*a, **k):
            self.unknown.append(name)
            return None
        return unknown


class FakePipe:
    def __init__(self, r):
        self.r, self.watched, self.buffer = r, {}, []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def watch(self, key):
        self.watched = {key: self.r.version.get(key, 0)}

    def unwatch(self):
        self.watched = {}

    def get(self, key):
        return self.r.get(key)

    def multi(self):
        self.buffer = []

    def setex(self, key, ttl, value):
        self.buffer.append((key, value))

    def set(self, key, value, *a, **k):
        self.buffer.append((key, value))

    def execute(self):
        for key, v in self.watched.items():
            if self.r.version.get(key, 0) != v:
                self.buffer = []
                raise redis_lib.WatchError()
        for key, value in self.buffer:
            self.r.set(key, value)
        self.buffer, self.watched = [], {}
        return [True]


fake_redis = FakeRedis()
redis_client.redis_conn = fake_redis

import openai_client  # noqa: E402

# The LLM: tests set LLM["fn"] = lambda messages -> {"content": ..., "tool_calls": [...]} (or raise).
LLM = {"fn": lambda messages: {"content": "Theek hai.", "tool_calls": []}, "calls": 0, "last": None}


def fake_chat_tools(messages, tools, **kw):
    LLM["calls"] += 1
    LLM["last"] = messages
    return LLM["fn"](messages)


openai_client.chat_tools = fake_chat_tools

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from livekit_voice import brain_route  # noqa: E402


async def _no_limits(user_id):
    return None


brain_route._check_rate_limits = _no_limits
brain_route._demo_voice_message = lambda *a, **k: None

app = FastAPI()
app.include_router(brain_route.router)

OWNER, OTHER = "usr_ctx_owner", "usr_ctx_other"
OWN_TRIP, FOREIGN_TRIP = "trip_ctx_own", "trip_ctx_foreign"


def seed_trips() -> None:
    """Two users, one trip each (the trip rows are all the route needs; the user ids are plain strings there)."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()
    with database.SessionLocal() as db:
        for tid, uid, title in ((OWN_TRIP, OWNER, "Jaipur trip"), (FOREIGN_TRIP, OTHER, "Goa trip")):
            if db.get(TripModel, tid) is None:
                db.add(TripModel(id=tid, user_id=uid, title=title, status="PLANNING", start_date="2027-02-01",
                                 end_date="2027-02-03", total_days=3, destination={"name": title.split()[0]},
                                 travelers=[], budget={}, created_at=now, updated_at=now))
        db.commit()


def turn_body(**fields) -> dict:
    body = {"user_id": OWNER, "conversation_id": "voice-ctxtest", "utterance_id": "utt-001",
            "text": "Mujhe aaj ka plan batao", "language": "hi-IN", "audio_ms": 1500}
    body.update(fields)
    return {k: v for k, v in body.items() if v is not ...}   # ... = leave the field out


def post_turn(client: "TestClient", body: dict):
    return client.post("/internal/voice/turn", headers={"x-agent-secret": SECRET}, json=body)
