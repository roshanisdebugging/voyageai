"""
The typed voice turns (routers/voice_text.py: /api/voice/text/turn, /control, /end): login, the user is the session's,
the same brain (ui_actions, pending confirmation), the per-user limits, the daily ceiling over all users.
App DB = SQLite, Redis = local, OpenAI simulated. Run from backend/: python -m tests.test_voice_text
"""
import os
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
os.environ["VOICE_TTS_ENABLED"] = "false"
for name in ("VOICE_DEBUG_STORE", "VOICE_TEXT_GLOBAL_PER_DAY", "AGENT_INTERNAL_SECRET", "MIC_OPTION"):
    os.environ.pop(name, None)      # no agent secret, no LiveKit: the text route needs neither

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'text.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import main  # noqa: E402
import openai_client  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from models_package import TripExpenseModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from redis_client import redis_conn  # noqa: E402
from routers import voice_text  # noqa: E402
from trip_lifecycle import today_ist  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)
CEILING_KEY = f"voice:text:global:{today_ist()}"
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" and not cond else ""), flush=True)


def clear_limits(ceiling=True):
    for key in redis_conn.scan_iter("rl:*"):
        redis_conn.delete(key)
    if ceiling:
        redis_conn.delete(CEILING_KEY)


def used():
    return int(redis_conn.get(CEILING_KEY) or 0)


def tool(name, **args):
    return {"content": None, "tool_calls": [{"name": name, "arguments": args}]}


NOW = datetime.now(timezone.utc).isoformat()
TRIP = f"trip_txt_{uuid.uuid4().hex[:6]}"


def expenses():
    with database.SessionLocal() as db:
        return [(e.trip_id, e.amount) for e in db.query(TripExpenseModel).all()]


clear_limits()
with TestClient(main.app) as c, mock.patch.object(openai_client, "chat_tools") as llm:
    users = {}
    for who in ("a", "b"):
        r = c.post("/api/auth/register", json={"name": f"Text {who}", "email": f"txt{who}_{uuid.uuid4().hex[:6]}@example.com",
                                               "password": "secret123"}).json()
        users[who] = (r["token"], r["user"]["id"])
    c.cookies.clear()
    with database.SessionLocal() as db:
        db.add(TripModel(id=TRIP, user_id=users["a"][1], title="Jaipur", status="PLANNING", start_date=today_ist().isoformat(),
                         end_date=today_ist().isoformat(), total_days=1, destination={"name": "Jaipur"}, travelers=[],
                         budget={"targetAmount": 20000}, created_at=NOW, updated_at=NOW, itinerary_status="READY"))
        db.commit()

    def post(path, body, who="a"):
        headers = {"Authorization": f"Bearer {users[who][0]}"} if who else {}
        return c.post(f"/api/voice/text/{path}", json={"conversation_id": "conv_txt", **body}, headers=headers)

    def turn(text, who="a", **body):
        return post("turn", {"text": text, **body}, who).json()

    # ---- who may call it
    for path, body in (("turn", {"text": "hi"}), ("control", {"kind": "cancel"}), ("end", {})):
        check(f"{path}: 401 without a login", post(path, body, None).status_code == 401)
    check("an empty text is refused", post("turn", {"text": "   "}).status_code == 422)
    check("a conversation id with other characters is refused", post("turn", {"text": "hi", "conversation_id": "a:b"}).status_code == 422)
    check("none of those reached the model or the ceiling", llm.call_count == 0 and used() == 0)

    # ---- a turn: the same brain, its ui_actions
    llm.return_value = tool("navigate", page="my_trips")
    out = turn("show my trips")
    check("a turn answers", out.get("ok") is True, out)
    nav = [a for a in out["reply"]["ui_actions"] if a.get("type") == "navigate"]
    check("its ui_actions come with it", len(nav) == 1 and out["reply"]["action"] == "navigate:my_trips", out["reply"])
    check("no audio fields", not {"reply_audio_base64", "mime", "tts_ms"} & set(out["reply"]))
    check("it counts once", used() == 1 and 0 < redis_conn.ttl(CEILING_KEY) <= 2 * 86_400)

    # ---- the Confirm card
    llm.return_value = tool("add_expense", amount=500, category="food", note="lunch")
    out = turn("add 500 rupees for lunch", trip_id=TRIP)
    card = (out.get("reply") or {}).get("pending_confirmation")
    check("a big action asks first: pending_confirmation, nothing saved", bool(card and card.get("id")) and expenses() == [], out)
    stolen = post("control", {"kind": "confirm", "pending_id": card["id"], "trip_id": TRIP}, "b").json()
    check("another user can't confirm it (same conversation id)", not stolen["result"]["ok"] and expenses() == [], stolen)
    forged = post("control", {"kind": "confirm", "pending_id": card["id"], "trip_id": TRIP, "user_id": users["a"][1]}, "b").json()
    check("a user_id in the body changes nothing", not forged["result"]["ok"] and expenses() == [], forged)
    done = post("control", {"kind": "confirm", "pending_id": card["id"], "trip_id": TRIP}).json()
    check("Confirm runs it", done["result"]["ok"] and expenses() == [(TRIP, 500)], (done, expenses()))
    again = post("control", {"kind": "confirm", "pending_id": card["id"], "trip_id": TRIP}).json()
    check("... once", not again["result"]["ok"] and len(expenses()) == 1, again)
    card = turn("add 700 for a cab", trip_id=TRIP)["reply"]["pending_confirmation"]
    gone = post("control", {"kind": "cancel", "pending_id": card["id"]}).json()
    check("Cancel saves nothing", gone["result"]["ok"] and len(expenses()) == 1, gone)
    out = turn("add 900 for dinner", "b", trip_id=TRIP)
    check("another user's trip id is ignored: nothing to confirm", out.get("ok") and not out["reply"].get("pending_confirmation"), out)
    turn("add 800 for tickets", trip_id=TRIP)
    keys = lambda: [k for k in redis_conn.scan_iter(f"*{users['a'][1]}*conv_txt*")]  # noqa: E731
    before = keys()
    check("end clears the conversation", post("end", {}).json().get("ok") is True and before and len(keys()) < len(before), (before, keys()))

    # ---- failures: a code and plain words, never the technical detail
    clear_limits()
    llm.side_effect = RuntimeError("secret inside")
    out = turn("hello there")
    check("a failure carries no technical detail", "detail" not in out and "error_detail" not in (out.get("reply") or {})
          and "secret inside" not in str(out), out)
    llm.side_effect = None
    llm.return_value = tool("navigate", page="my_trips")

    # ---- 15 a minute per user, and a refused turn never uses up the ceiling
    clear_limits()
    answers = [turn("show my trips") for _ in range(16)]
    check("15 turns run, the 16th is rate_limited", all(a["ok"] for a in answers[:15]) and answers[15].get("error") == "rate_limited", answers[15])
    check("the refused one didn't count against everyone", used() == 15, used())
    check("another user isn't limited by it", turn("show my trips", "b").get("ok") is True)
    from livekit_voice import brain_route
    check("spoken turns share the same per-user counters", voice_text.brain is brain_route
          and bool(list(redis_conn.scan_iter(f"rl:ws:voice:*{users['a'][1]}*"))))

    # ---- the ceiling over all users
    clear_limits()
    calls = llm.call_count
    with mock.patch.dict(os.environ, {"VOICE_TEXT_GLOBAL_PER_DAY": "2"}):
        first = [turn("show my trips", w) for w in ("a", "b")]
        refused = [turn("show my trips", w) for w in ("a", "b")]
        check("two users share it: two turns run", all(a["ok"] for a in first), first)
        check("then every caller gets the busy message", all(a == {"ok": False, "error": "voice_busy",
              "message": "Voice is busy right now. Please try again later."} for a in refused), refused)
        check("... and OpenAI isn't called", llm.call_count == calls + 2, llm.call_count - calls)
        check("Cancel still works while it's tripped", post("control", {"kind": "cancel"}).status_code == 200)
    with mock.patch.dict(os.environ, {"VOICE_TEXT_GLOBAL_PER_DAY": "0"}):
        check("0 = no typed turns", turn("show my trips").get("error") == "voice_busy")
    for raw, want in (("", 2000), ("abc", 2000), ("-5", 2000), ("50", 50)):
        with mock.patch.dict(os.environ, {"VOICE_TEXT_GLOBAL_PER_DAY": raw}):
            check(f"VOICE_TEXT_GLOBAL_PER_DAY={raw!r} -> {want}", voice_text.global_per_day() == want)
    calls = llm.call_count
    with mock.patch("redis_client.redis_conn.incr", side_effect=ConnectionError("down")):
        out = turn("show my trips")
    check("the ceiling can't be read: refused, plain words", out.get("error") == "unavailable" and llm.call_count == calls, out)

clear_limits()
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
