"""Speech-to-text for each utterance: Sarvam by default; STT_COMPARE=1 adds OpenAI side by side.

Each provider is one small blocking function with the same shape:
    pcm (16 kHz mono int16 bytes) -> {"text", "language", "stt_seconds"}, or raises ProviderError(code).
transcribe_both() runs the active ones in parallel threads; a failure in one never stops the other.
Error codes are short labels (HTTP status + the provider's error code); never a key or a response body.
"stt_seconds" = wall time of the HTTP call: WAV header + connection (if a new one is needed) + upload
+ provider processing + download. Not included: waiting for a free thread before the call starts.
"""

import asyncio
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path
from typing import Callable, Dict, Optional

import requests
from requests.adapters import HTTPAdapter

# Reuse the backend's OpenAI transcription (backend/voice/stt.py). It needs only `requests`,
# so it imports cleanly in the agent venv. Same model (VOICE_STT_MODEL), Hinglish hint and
# VOICE_STT_LANGUAGES handling as the push-to-talk voice.
BACKEND = Path(__file__).resolve().parent.parent
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
from voice.stt import OpenAITranscribeSTT, STTError, is_prompt_echo, pcm_to_wav  # noqa: E402

# ---- Sarvam settings (docs: docs.sarvam.ai/api-reference-docs/speech-to-text/transcribe) ----
SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"  # REST: audio up to 30 s
SARVAM_MODEL = "saaras:v4"
SARVAM_MODE = "translit"      # Roman script, comparable with OpenAI; try "codemix" next
SARVAM_LANGUAGE = "unknown"   # auto-detect; "hi-IN" would pin Hindi
# Words to bias recognition toward (saaras:v4 only; a bias, not a guarantee). "trips" was heard as "tips"
# ("Mere saare tips batao"). ["trip","trips"] fixed that but turned "Packing ke tips do" into "Tripping ke tips do";
# ["trips"] alone (5 runs per clip): "Mere saare trips" 5/5 clips right, "Packing ke tips do" kept. Adding "itinerary"
# fixed "Itinerary dikhao" but made "home page pe le chalo" -> "likh chalo" (77 command clips), so it is not used.
SARVAM_KEYTERMS = ["trips"]
logger = logging.getLogger("cruiser-agent")
TIMEOUT_S = 20
MAX_TEXT_CHARS = 4000         # keeps one data message far below LiveKit's 15 KiB limit
# -----------------------------------------------------------------------------------------------


class ProviderError(Exception):
    """A provider failed. .code is a short label that is safe to log and show."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


# One keep-alive HTTP session per worker process, so calls after the first skip the TCP + TLS
# handshake (~0.5-1 s on a slow link). urllib3's pool is thread-safe; concurrent utterances each
# take their own pooled connection.
_sarvam_session: Optional[requests.Session] = None
_session_lock = threading.Lock()


def _session() -> requests.Session:
    global _sarvam_session
    with _session_lock:
        if _sarvam_session is None:
            s = requests.Session()
            s.mount("https://", HTTPAdapter(pool_connections=1, pool_maxsize=4))
            _sarvam_session = s
        return _sarvam_session


SARVAM_WARM_URL = "https://api.sarvam.ai/"   # not an API endpoint: 404, nothing billed
WARM_TIMEOUT_S = 5


def warm_sarvam() -> Dict:
    """Opens the keep-alive connection sarvam_stt uses (DNS + TCP + TLS), so the first utterance skips it.
    A GET with NO key header to a non-API URL: never billed. Never raises. -> {"ms", "status"} or {"ms", "error"}."""
    started = time.perf_counter()
    try:
        res = _session().get(SARVAM_WARM_URL, timeout=WARM_TIMEOUT_S)
        return {"ms": int((time.perf_counter() - started) * 1000), "status": res.status_code}
    except Exception as err:
        return {"ms": int((time.perf_counter() - started) * 1000), "error": type(err).__name__}


PINNED_MODE = "codemix"       # a language chosen on the page (a pack's): native script, English words stay English


def sarvam_stt(pcm: bytes, pin: Optional[str] = None) -> Dict:
    """pin = a Sarvam language code ("ta-IN") for a language the user chose that has one (voice/languages.py
    sarvam_stt_code); None = the request exactly as before (language_code=unknown, Roman script)."""
    key = (os.getenv("SARVAM_API_KEY") or "").strip()
    if not key:
        raise ProviderError("no_api_key")
    started = time.perf_counter()

    def post() -> requests.Response:
        return _session().post(
            SARVAM_STT_URL,
            headers={"api-subscription-key": key},
            files={"file": ("speech.wav", pcm_to_wav(pcm), "audio/wav")},
            data={"model": SARVAM_MODEL, "mode": PINNED_MODE if pin else SARVAM_MODE,
                  "language_code": pin or SARVAM_LANGUAGE,
                  "keyterms": json.dumps(SARVAM_KEYTERMS)},   # one form field: a JSON array
            timeout=TIMEOUT_S,
        )

    try:
        try:
            res = post()
        except requests.ConnectionError as err:
            if isinstance(err, requests.Timeout):
                raise
            # A kept-alive connection the server closed while idle: try once more on a new one.
            res = post()
    except requests.RequestException as err:
        raise ProviderError(f"request_failed:{type(err).__name__}") from err
    seconds = time.perf_counter() - started
    if res.status_code >= 400:
        try:  # Sarvam's error.code only (e.g. invalid_api_key_error), never the message
            err_obj = res.json().get("error")
            code = str((err_obj.get("code") if isinstance(err_obj, dict) else "") or "")[:40]
        except Exception:
            code = "non_json_body"
        raise ProviderError(f"http_{res.status_code}" + (f":{code}" if code else ""))
    try:
        body = res.json()
    except ValueError as err:
        raise ProviderError("non_json_body") from err
    heard = body.get("language_code")
    if pin and heard and str(heard).lower() != pin.lower():     # logged (codes only, never words); the turn goes on
        logger.warning("stt pinned %s but Sarvam heard %s", pin, str(heard)[:12])
    return {"text": (body.get("transcript") or "").strip(),
            "language": heard,
            "stt_seconds": seconds}


def openai_stt(pcm: bytes) -> Dict:
    """Comparison / fallback only (STT_COMPARE=1). Unchanged: a new connection per call."""
    try:
        r = OpenAITranscribeSTT().transcribe(pcm)
    except STTError as err:  # messages like "OpenAI HTTP 401 invalid_api_key"; no key in them
        raise ProviderError(str(err)[:80]) from err
    return {"text": r.text, "language": r.language, "stt_seconds": r.latency_ms / 1000}


PROVIDERS: Dict[str, Callable[[bytes], Dict]] = {"sarvam": sarvam_stt, "openai": openai_stt}


def active_providers() -> Dict[str, Callable[[bytes], Dict]]:
    """Sarvam only, unless STT_COMPARE=1 (then every provider). Read per call, after .env is loaded."""
    if os.getenv("STT_COMPARE", "0") == "1":
        return PROVIDERS
    return {"sarvam": PROVIDERS["sarvam"]}


def _result(name: str, out) -> Dict:
    """One provider's entry in the data message."""
    if isinstance(out, BaseException):
        code = out.code if isinstance(out, ProviderError) else f"exception:{type(out).__name__}"
        return {"text": "", "language": None, "seconds": None, "error": code, "echo": False}
    text = out["text"][:MAX_TEXT_CHARS]
    return {"text": text, "language": out["language"], "seconds": round(out["stt_seconds"], 2), "error": None,
            # gpt-transcribe sometimes returns our spelling hint itself on short clips; mark it, don't hide it
            "echo": name == "openai" and bool(text) and is_prompt_echo(text)}


async def transcribe_both(pcm: bytes, providers: Optional[Dict[str, Callable[[bytes], Dict]]] = None,
                          pin: Optional[str] = None) -> Dict[str, Dict]:
    """pin: Sarvam's language code for a chosen language that has one; only Sarvam gets it (and only then is the
    call different from before)."""
    providers = providers or active_providers()
    names = list(providers)
    outs = await asyncio.gather(*(asyncio.to_thread(*((providers[n], pcm, pin) if (pin and n == "sarvam") else (providers[n], pcm)))
                                  for n in names), return_exceptions=True)
    return {n: _result(n, out) for n, out in zip(names, outs)}


def describe(name: str, r: Dict) -> str:
    """'sarvam -> '...' (0.61 s)': WITH the words. Only for the .txt file (VOICE_DEBUG_WAV) and, with
    VOICE_LOG_TRANSCRIPTS=1, the log."""
    if r["error"]:
        return f"{name} -> ERROR {r['error']}"
    return f"{name} -> '{r['text']}' ({r['seconds']:.2f} s){' (echo)' if r['echo'] else ''}"


def describe_counts(name: str, r: Dict) -> str:
    """'sarvam -> 23 chars, hi-IN (0.61 s)': the log line by default. Length, language and seconds; never words."""
    if r["error"]:
        return f"{name} -> ERROR {r['error']}"
    return (f"{name} -> {len(r['text'] or '')} chars, {r['language'] or '-'} ({r['seconds']:.2f} s)"
            f"{' (echo)' if r['echo'] else ''}")
