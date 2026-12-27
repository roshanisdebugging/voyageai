"""Agent side of the internal brain routes (backend/livekit_voice/brain_route.py).

Calls uvicorn directly (BACKEND_INTERNAL_URL, default http://127.0.0.1:8000), never through nginx/ngrok:
the proxies return 404 for /internal/, and the route refuses proxied requests.
Blocking (requests): call from a thread. Errors are short codes, never the secret or a response body.
"""

import os
import threading
from typing import Dict, Optional

import requests

TURN_TIMEOUT_S = 40   # a brain turn can be an LLM call plus a tool (Gemini answer, Google look-up)
CONTROL_TIMEOUT_S = 40  # a confirm can create a trip or queue a rebuild
END_TIMEOUT_S = 5
WARM_TIMEOUT_S = 15  # session start: opens the backend's OpenAI / DB / Redis connections (nothing billed)

_session: Optional[requests.Session] = None
_lock = threading.Lock()


class BrainError(Exception):
    """.code is a short label that is safe to log and send to the page; .message the backend's text for the user
    (e.g. "Too many voice requests. Try again in a minute."), when it sent one."""

    def __init__(self, code: str, message: Optional[str] = None):
        super().__init__(code)
        self.code = code
        self.message = message


def _http() -> requests.Session:
    global _session
    with _lock:
        if _session is None:
            _session = requests.Session()
            _session.trust_env = False  # never route 127.0.0.1 through a system proxy
        return _session


def _post(path: str, payload: Dict, timeout: float) -> Dict:
    secret = (os.getenv("AGENT_INTERNAL_SECRET") or "").strip()
    if not secret:
        raise BrainError("no_agent_secret")
    base = (os.getenv("BACKEND_INTERNAL_URL") or "http://127.0.0.1:8000").rstrip("/")
    try:
        res = _http().post(base + path, json=payload, headers={"X-Agent-Secret": secret}, timeout=timeout)
    except requests.Timeout as err:
        raise BrainError("timeout") from err
    except requests.RequestException as err:
        raise BrainError(f"backend_unreachable:{type(err).__name__}") from err
    if res.status_code != 200:
        raise BrainError(f"http_{res.status_code}")
    try:
        return res.json()
    except ValueError as err:
        raise BrainError("non_json_body") from err


def call_turn(payload: Dict) -> Dict:
    """One brain turn. Returns {"brain_ms", "reply": {reply_text, ui_actions, ...}}; raises BrainError."""
    body = _post("/internal/voice/turn", payload, TURN_TIMEOUT_S)
    if not body.get("ok"):   # e.g. rate_limited, turn_crashed
        raise BrainError(str(body.get("error") or "brain_failed")[:40], str(body.get("message") or "")[:200] or None)
    return body


def call_control(payload: Dict) -> Dict:
    """The Confirm card's confirm / cancel, or draft_done. Returns the confirm_result message ({} for draft_done)."""
    body = _post("/internal/voice/control", payload, CONTROL_TIMEOUT_S)
    return body.get("result") or {}


def reply_interrupted(payload: Dict) -> Dict:
    """Step 7 stage 3: a reply was cut (or dropped) by barge-in. payload: user_id, conversation_id, utterance_id,
    played_ms, total_ms (None while its audio was still arriving), received_ms. The backend replaces that reply in
    the conversation memory with roughly the part heard + "[interrupted]". Returns {"ok", "found"}."""
    return _post("/internal/voice/reply_interrupted", payload, END_TIMEOUT_S)


def debug_failure(payload: Dict) -> Dict:
    """Test-only (VOICE_DEBUG_STORE=true): a speech-to-text / TTS failure, for the backend's voice debug store."""
    return _post("/internal/voice/debug_failure", payload, END_TIMEOUT_S)


def end_session(user_id: str, conversation_id: str) -> None:
    _post("/internal/voice/end", {"user_id": user_id, "conversation_id": conversation_id}, END_TIMEOUT_S)


def warm() -> Dict:
    """Session start: the backend opens its OpenAI, DB and Redis connections before the first turn (and this
    process's keep-alive connection to the backend). Nothing is billed. Raises BrainError like the others."""
    return _post("/internal/voice/warm", {}, WARM_TIMEOUT_S)
