"""Is this machine ready for the LiveKit voice? Checks, in order:

  1. the backend venv (this Python): the packages the voice routes need;
  2. the agent venv (backend/livekit_voice/.venv): livekit-agents, the bundled Silero model, aiohttp;
  3. the pre-made audio (ack_cache/): one file per line and language for the current voice (make_acks.py makes them);
  4. backend/.env: every required setting is present (prints "set" / "MISSING", NEVER a value), and which privacy /
     barge-in switches are on;
  5. the backend: POST /internal/voice/warm on BACKEND_INTERNAL_URL (default http://127.0.0.1:8000) with the agent
     secret: reachable, the secret matches, and the backend's OpenAI / DB / Redis answer. Nothing is billed (OpenAI:
     the model list only). --no-backend skips it.

Run from backend/ with the backend venv:   venv\\Scripts\\python -m scripts.check_voice_setup [--no-backend]
Exit code 0 = everything required is in place; 1 = something is missing (each FAIL line says what to do).
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
AGENT_DIR = BACKEND / "livekit_voice"
REQUIRED = ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "LIVEKIT_VOICE_ALLOWED_USERS",
            "AGENT_INTERNAL_SECRET", "SARVAM_API_KEY", "OPENAI_API_KEY", "DATABASE_URL"]
SWITCHES = [("VOICE_DEBUG_WAV", "1"), ("STT_COMPARE", "1"), ("VOICE_LOG_TRANSCRIPTS", "1"), ("BARGE_IN", "1"),
            ("VOICE_DEBUG_STORE", "true")]

failed = 0


def say(kind: str, text: str) -> None:
    global failed
    failed += kind == "FAIL"
    print(f"{kind:4} {text}")


def settings() -> dict:
    """backend/.env, then the shell (the shell wins, as in the agent). Values stay in this process."""
    values = {}
    try:
        from dotenv import dotenv_values
        values.update({k: v for k, v in dotenv_values(BACKEND / ".env").items() if v is not None})
    except Exception as err:
        say("FAIL", f"backend/.env not readable ({type(err).__name__}): create it (see livekit_voice/voice.env.example)")
    values.update({k: v for k, v in os.environ.items() if k in REQUIRED or k.startswith(("LIVEKIT_", "VOICE_",
                                                                                      "BARGE_IN", "BACKEND_",
                                                                                      "MIC_OPTION"))})
    return values


def check_backend_venv() -> None:
    print("== 1. backend venv (this Python)")
    missing = []
    for mod in ("fastapi", "sqlalchemy", "redis", "requests", "dotenv", "livekit.api"):
        try:
            __import__(mod)
        except Exception:
            missing.append(mod)
    if missing:
        say("FAIL", f"missing packages: {', '.join(missing)}: venv\\Scripts\\pip install -r requirements.txt")
    else:
        say("OK", f"Python {sys.version.split()[0]}, voice packages importable")


AGENT_PROBE = r"""
import json, sys
from pathlib import Path
out = {}
try:
    from dotenv import load_dotenv
    load_dotenv(Path("..") / ".env")
    import livekit.agents, aiohttp
    import livekit.plugins.silero as silero
    out["agents"] = livekit.agents.__version__
    out["silero_model"] = any(Path(silero.__file__).parent.rglob("silero_vad.onnx"))
except Exception as err:
    out["import_error"] = f"{type(err).__name__}: {str(err)[:120]}"
try:
    import acks, tts_live
    out["audio"] = acks.status(tts_live.sample_rate())
except Exception as err:
    out["audio_error"] = f"{type(err).__name__}: {str(err)[:120]}"
print(json.dumps(out))
"""


def agent_python() -> Path:
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python"):
        p = AGENT_DIR / rel
        if p.exists():
            return p
    return AGENT_DIR / ".venv/Scripts/python.exe"


def check_agent_venv() -> None:
    print("== 2. agent venv (livekit_voice/.venv)")
    py = agent_python()
    if not py.exists():
        say("FAIL", "no agent venv: cd livekit_voice; python -m venv .venv; "
                    ".venv\\Scripts\\pip install -r requirements-agent.txt")
        print("== 3. pre-made audio: skipped (needs the agent venv)")
        return
    try:
        res = subprocess.run([str(py), "-c", AGENT_PROBE], cwd=AGENT_DIR, capture_output=True, text=True, timeout=120)
        out = json.loads(res.stdout.strip().splitlines()[-1]) if res.stdout.strip() else {}
    except Exception as err:
        say("FAIL", f"agent venv didn't run ({type(err).__name__})")
        return
    if out.get("import_error") or not out.get("agents"):
        say("FAIL", f"agent packages: {out.get('import_error') or 'not importable'}: "
                    ".venv\\Scripts\\pip install -r requirements-agent.txt")
    else:
        say("OK", f"livekit-agents {out['agents']}")
        say("OK" if out.get("silero_model") else "FAIL",
            "Silero VAD model bundled" if out.get("silero_model") else "Silero VAD model missing: reinstall "
            "livekit-plugins-silero")
    print("== 3. pre-made audio (ack_cache/, for the current voice)")
    audio = out.get("audio")
    if not isinstance(audio, dict):
        say("FAIL", f"couldn't check ({out.get('audio_error') or 'no answer'})")
        return
    missing = sorted(name for name, ok in audio.items() if not ok)
    if missing:
        say("FAIL", f"{len(missing)} of {len(audio)} missing ({', '.join(missing)}): cd livekit_voice; "
                    ".venv\\Scripts\\python make_acks.py  (a short Sarvam call per missing file)")
    else:
        say("OK", f"all {len(audio)} present ({', '.join(sorted(audio))})")


def check_settings(values: dict) -> None:
    print("== 4. settings (backend/.env + shell; values never printed)")
    for name in REQUIRED:
        present = bool((values.get(name) or "").strip())
        say("OK" if present else "FAIL", f"{name}: {'set' if present else 'MISSING'}")
    url = (values.get("LIVEKIT_URL") or "").strip()
    if url and not url.startswith(("wss://", "ws://")):
        say("WARN", "LIVEKIT_URL doesn't start with wss:// (LiveKit expects a WebSocket URL)")
    secret = (values.get("AGENT_INTERNAL_SECRET") or "").strip()
    if secret and len(secret) < 24:
        say("WARN", "AGENT_INTERNAL_SECRET is short (< 24 characters): use a long random string")
    on = [name for name, value in SWITCHES if (values.get(name) or "").strip().lower() == value]
    print(f"INFO privacy / barge-in switches on: {', '.join(on) if on else 'none'} "
          f"(on a server all of these must be off)")
    mic = "livekit" if (values.get("MIC_OPTION") or "").strip().lower() == "livekit" else "normal"
    print(f"INFO MIC_OPTION: {mic}" + ("" if mic == "livekit" else " (everyone gets the push-to-talk mic; set "
                                                                  "MIC_OPTION=livekit for the LiveKit mic)"))
    custom = bool((values.get("BACKEND_INTERNAL_URL") or "").strip())
    print(f"INFO BACKEND_INTERNAL_URL: {'set' if custom else 'default http://127.0.0.1:8000'}")


def check_backend(values: dict) -> None:
    print("== 5. backend (/internal/voice/warm; nothing billed)")
    base = ((values.get("BACKEND_INTERNAL_URL") or "").strip() or "http://127.0.0.1:8000").rstrip("/")
    secret = (values.get("AGENT_INTERNAL_SECRET") or "").strip()
    if not secret:
        say("FAIL", "skipped: AGENT_INTERNAL_SECRET is missing")
        return
    req = urllib.request.Request(base + "/internal/voice/warm", data=b"{}", method="POST",
                                 headers={"X-Agent-Secret": secret, "Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # never through a system proxy
    try:
        with opener.open(req, timeout=20) as res:
            body = json.loads(res.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        hint = {403: "the backend has a DIFFERENT AGENT_INTERNAL_SECRET (restart uvicorn after editing .env)",
                503: "the backend has no AGENT_INTERNAL_SECRET (set it in backend/.env, restart uvicorn)",
                404: "not the voice backend (a proxy? BACKEND_INTERNAL_URL must be uvicorn itself, e.g. :8000)"}
        say("FAIL", f"HTTP {err.code}: {hint.get(err.code, 'unexpected answer')}")
        return
    except Exception as err:
        say("FAIL", f"not reachable ({type(err).__name__}): is uvicorn running on the port BACKEND_INTERNAL_URL "
                    f"names (default 8000)?")
        return
    if body.get("skipped"):
        say("OK", f"reachable, secret accepted (warm-up skipped: {body['skipped']})")
        return
    say("OK", f"reachable, secret accepted ({body.get('ms')} ms)")
    db = body.get("db_ms") or []
    say("OK" if body.get("openai") == 200 else "WARN", f"backend -> OpenAI: HTTP {body.get('openai')}")
    say("OK" if db and all(isinstance(x, (int, float)) for x in db) else "FAIL", f"backend -> database: {db} ms")
    say("OK" if isinstance(body.get("redis_ms"), (int, float)) else "FAIL", f"backend -> Redis: {body.get('redis_ms')} ms")


def main() -> int:
    values = settings()
    check_backend_venv()
    check_agent_venv()
    check_settings(values)
    if "--no-backend" in sys.argv:
        print("== 5. backend: skipped (--no-backend)")
    else:
        check_backend(values)
    print("\n" + ("READY" if not failed else f"NOT READY: {failed} problem(s) above"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
