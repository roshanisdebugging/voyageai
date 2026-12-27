"""
Voice step 1 backend checks: app DB = SQLite, Redis = local, through the LiveKit routes (/internal/voice/*; no AI calls),
debug store = a throwaway LOCAL Postgres DB (voice_test_ci, dropped at the end).
Run from backend/: python -m tests.test_voice_step1
The debug-store checks need a LOCAL Postgres admin URL: VOICE_TEST_PG_ADMIN_URL, or else the
user/password of VOICE_DEBUG_DATABASE_URL in backend/.env (database `postgres`). Without one they are skipped.
"""
import json
import math
import os
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
import time
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ.pop("VOICE_DEBUG_STORE", None)
os.environ["VOICE_TTS_ENABLED"] = "false"  # step 1 behaviour only; step 1b is tests/test_voice_step1b.py
os.environ["OPENAI_API_KEY"] = ""  # the step 2 agent fails fast (no network); tests/test_voice_step2.py covers it
from pathlib import Path
import tempfile

# backend/ on the import path, so this runs as `python -m tests.<name>` or `python tests/<name>.py` from backend/.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")
os.environ["VOICE_ERROR_LOG_PATH"] = os.path.join(SCRATCH, "voice_errors.md")   # never backend/logs/
scratch = SCRATCH

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from sqlalchemy.engine import make_url


def _local_admin_url():
    raw = os.getenv("VOICE_TEST_PG_ADMIN_URL")
    if not raw:
        from dotenv import dotenv_values  # read one value; the app's load_dotenv stays disabled
        raw = (dotenv_values(BACKEND_DIR / ".env").get("VOICE_DEBUG_DATABASE_URL") or "").strip()
        if raw:
            raw = make_url(raw).set(database="postgres").render_as_string(hide_password=False)
    if raw and (make_url(raw).host or "") in ("localhost", "127.0.0.1", "::1"):
        return raw
    return None


ADMIN_URL = _local_admin_url()
CI_DB = "voice_test_ci"
CI_URL = make_url(ADMIN_URL).set(database=CI_DB).render_as_string(hide_password=False) if ADMIN_URL else None
admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT") if ADMIN_URL else None
if admin:
    with admin.connect() as c:
        c.execute(text(f"DROP DATABASE IF EXISTS {CI_DB}"))
        c.execute(text(f"CREATE DATABASE {CI_DB}"))

import database

db_path = os.path.join(scratch, "voice1.db")
if os.path.exists(db_path):
    os.remove(db_path)
database.engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

from tests import voice_http_helper as H  # noqa: E402  (before main: sets the agent secret)
import main  # noqa: E402
from routers import ws_app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from redis_client import redis_conn  # noqa: E402
from voice import debug_store, pipeline  # noqa: E402
from voice.agent import AgentResult  # noqa: E402

ws_app.SessionLocal = database.SessionLocal
database.Base.metadata.create_all(bind=database.engine)
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


ORIGIN = {"origin": "http://localhost:5173"}


def pcm(seconds, freq=440.0):
    n = int(16000 * seconds)
    return b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * freq * i / 16000))) for i in range(n))


def fake_agent(text, language, **kw):
    time.sleep(fake_agent.delay)
    return AgentResult("Theek hai.", action="reply")


fake_agent.delay = 0.0


client = TestClient(main.app)
client.__enter__()
r = client.post("/api/auth/register", json={"name": "Voice Tester", "email": "voice1@example.com", "password": "secret123"})
token, user_id = r.json()["token"], r.json()["user"]["id"]
r2 = client.post("/api/auth/register", json={"name": "Other Tester", "email": "voice2@example.com", "password": "secret123"})
token2, user2 = r2.json()["token"], r2.json()["user"]["id"]
client.cookies.clear()


with mock.patch.object(pipeline, "run_agent", fake_agent):
    # ---- login: the token route is what the browser calls; the voice routes take only the agent's secret
    os.environ["MIC_OPTION"] = "livekit"
    os.environ["LIVEKIT_VOICE_ALLOWED_USERS"] = user_id
    os.environ.update(LIVEKIT_URL="wss://fake.invalid", LIVEKIT_API_KEY="k", LIVEKIT_API_SECRET="s" * 32)
    r = client.post("/api/voice/token", json={}, headers={"Authorization": "Bearer not-a-real-token"})
    check("bad token refused", r.status_code == 401, r.status_code)
    r = client.post("/api/voice/token", json={})
    check("no login: refused", r.status_code == 401, r.status_code)
    client.cookies.set("voyageai_session", token)
    r = client.post("/api/voice/token", json={})
    check("login by cookie", r.status_code == 200 and r.json().get("token"), r.status_code)
    client.cookies.clear()
    r = client.post("/api/voice/token", json={}, headers={"Authorization": f"Bearer {token}"})
    check("login by token header", r.status_code == 200 and r.json().get("token"), r.status_code)

    # ---- /ws/app keeps working while a voice turn runs
    fake_agent.delay = 2.0
    with ThreadPoolExecutor(1) as pool:
        slow = pool.submit(H.turn, client, user_id, "conv1", "mujhe jaipur jaana hai")
        time.sleep(0.3)
        with client.websocket_connect("/ws/app", headers=ORIGIN) as app_ws:
            t0 = time.perf_counter()
            app_ws.send_json({"id": "a1", "action": "trips:list", "payload": {"token": token}})
            while app_ws.receive_json().get("id") != "a1":
                pass
            took = time.perf_counter() - t0
        check("/ws/app answers during a voice turn", took < 1.0 and not slow.done(), f"{took:.2f}s")
        check("slow turn still completes", slow.result().get("ok") is True)
    fake_agent.delay = 0.0

    # ---- nothing stored when the debug store is off
    audio_dir = os.path.join(scratch, "voice_audio_ci")
    import shutil
    shutil.rmtree(audio_dir, ignore_errors=True)
    os.environ["VOICE_DEBUG_AUDIO_DIR"] = audio_dir
    check("debug store off by default", debug_store.enabled() is False)
    check("no audio folder written while off", not os.path.exists(audio_dir))

    # ---- rate limit: 15 a minute
    for key in redis_conn.scan_iter("rl:*"):
        redis_conn.delete(key)
    codes = [H.turn(client, user2, "conv2", "haan").get("error") for _ in range(16)]
    check("16th turn in a minute -> rate_limited", codes[:15] == [None] * 15 and codes[15] == "rate_limited", codes[-3:])
    for key in redis_conn.scan_iter("rl:*"):
        redis_conn.delete(key)

    if ADMIN_URL:
        # ---- debug store ON (local throwaway Postgres)
        os.environ["VOICE_DEBUG_STORE"] = "true"
        os.environ["VOICE_DEBUG_DATABASE_URL"] = CI_URL
        debug_store._engine = None
        try:
            os.environ["VOICE_DEBUG_DATABASE_URL"] = "postgresql://u:p@db.example.com:5432/x"
            debug_store._engine = None
            debug_store._engine_or_create()
            check("non-local URL rejected", False)
        except RuntimeError:
            check("non-local URL rejected", True)
        os.environ["VOICE_DEBUG_DATABASE_URL"] = CI_URL
        debug_store._engine = None
        check("debug store on", debug_store.enabled() and debug_store.init())

        ROOM = "voice-room1"
        H.turn(client, user_id, ROOM, "mujhe jaipur jaana hai", pcm=pcm(1.0, 440), debug_stt_ms=123,
               debug_stt_model="saaras:v4", debug_before_ms=500)
        H.turn(client, user_id, ROOM, "mujhe jaipur jaana hai", pcm=pcm(1.5, 660), debug_stt_ms=123,
               debug_stt_model="saaras:v4", debug_before_ms=500)
        H.debug_failure(client, user_id, ROOM, "stt", "http_500", pcm=pcm(0.8, 880), stt_model="saaras:v4")
        H.end(client, user_id, ROOM)

        eng = create_engine(CI_URL)
        with eng.connect() as conn:
            rows = conn.execute(text("SELECT speech_id, session_id, user_id, conversation_id, turn_index, audio_path, audio_duration_ms, "
                                     "transcription, language, stt_provider, stt_model, stt_time_ms, total_time_ms, status, error "
                                     "FROM voice_speeches ORDER BY turn_index")).mappings().all()
            sess = conn.execute(text("SELECT * FROM voice_sessions")).mappings().all()
        check("3 rows in voice_speeches", len(rows) == 3, len(rows))
        if len(rows) == 3:
            r0 = rows[0]
            check("ids are real: session_id = conversation_id = the room, user_id", r0["speech_id"].startswith("turn_")
                  and r0["session_id"] == ROOM and r0["user_id"] == user_id and r0["conversation_id"] == ROOM)
            check("row has transcript and timings", r0["transcription"] == "mujhe jaipur jaana hai" and r0["stt_time_ms"] == 123
                  and r0["total_time_ms"] >= 500 and r0["audio_duration_ms"] == 1000 and r0["status"] == "ok"
                  and r0["stt_provider"] == "sarvam" and r0["stt_model"] == "saaras:v4", dict(r0))
            check("turn_index 1,2,3", [r["turn_index"] for r in rows] == [1, 2, 3])
            check("failed speech to text: failed row, no transcript", rows[2]["status"] == "failed" and rows[2]["transcription"] is None
                  and "stt_failed" in (rows[2]["error"] or "") and rows[2]["stt_model"] == "saaras:v4", dict(rows[2]))
            wav_paths = [r["audio_path"] for r in rows]
            check("a WAV per recording (also the failed one)", all(os.path.exists(p) for p in wav_paths), wav_paths)
            import wave
            with wave.open(wav_paths[1], "rb") as w:
                check("WAV is 16 kHz mono 16-bit, right length", (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) == (16000, 1, 2, 24000))
            check("voice_sessions row", len(sess) == 1 and sess[0]["speech_count"] == 3 and sess[0]["total_audio_ms"] == 3300
                  and sess[0]["avg_stt_time_ms"] == 123 and sess[0]["ended_at"] is not None, sess and dict(sess[0]))
            merged = sess[0]["merged_audio_path"] if sess else ""
            if merged and os.path.exists(merged):
                with wave.open(merged, "rb") as w:
                    frames = w.getnframes()
                check("session_full.wav = all recordings + 0.5 s gaps", frames == 16000 * (1.0 + 1.5 + 0.8) + 2 * 8000, frames)
            else:
                check("session_full.wav exists", False, merged)

        # a second call is its own session
        H.turn(client, user_id, "voice-room2", "haan", pcm=pcm(1.0))
        H.end(client, user_id, "voice-room2")
        with eng.connect() as conn:
            n = conn.execute(text("SELECT speech_count FROM voice_sessions WHERE session_id = 'voice-room2'")).scalar()
        check("another call gets its own voice_sessions row", n == 1, n)
        eng.dispose()

    else:
        print("SKIP debug-store checks: no local Postgres admin URL (see the docstring)")

client.__exit__(None, None, None)
debug_store._engine and debug_store._engine.dispose()
if admin:
    with admin.connect() as c:
        c.execute(text(f"DROP DATABASE IF EXISTS {CI_DB} WITH (FORCE)"))
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)
print(f"\n{sum(results)}/{len(results)} passed")
