"""Text-to-speech for the LiveKit agent (step 5): the reply text in, 16-bit mono PCM out.

Reuses backend/tts_service.py (the same Sarvam model, voice, pace, sample rate and 480-character cut as the
push-to-talk voice) and voice/tts.py's settings (VOICE_TTS_ENABLED, VOICE_TTS_SPEAKER). Never cached: a reply
can contain the user's own words (use_cache=False: no Redis read or write). One keep-alive HTTP session per
worker process, as for STT. Logs never contain the text or a key.
"""
import base64
import io
import os
import sys
import threading
import time
import wave
from dataclasses import dataclass
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.exceptions import ProtocolError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # backend/
import tts_service  # noqa: E402  (imports redis_client: the client object only; voice never touches Redis)
from voice.tts import tts_enabled, tts_speaker  # noqa: E402

DEFAULT_LANGUAGE = "hi-IN"


def sample_rate() -> int:
    """The rate Sarvam returns (SARVAM_TTS_SAMPLE_RATE); the agent's audio track is created at this rate."""
    return tts_service.tts_sample_rate()


class _KeepAlive(requests.Session):
    """One retry, on a new connection, only when the server closed an idle pooled connection (never after a
    timeout, a DNS failure or a refused connection)."""

    def post(self, url, **kwargs):  # type: ignore[override]
        try:
            return super().post(url, **kwargs)
        except requests.ConnectionError as exc:
            if isinstance(exc, requests.Timeout) or not (exc.args and isinstance(exc.args[0], ProtocolError)):
                raise
            return requests.post(url, **kwargs)


_lock = threading.Lock()
_sess: Optional[_KeepAlive] = None


def _session() -> _KeepAlive:
    global _sess
    with _lock:
        if _sess is None:
            s = _KeepAlive()
            s.mount("https://", HTTPAdapter(pool_connections=1, pool_maxsize=4))
            _sess = s
        return _sess


@dataclass
class Speech:
    pcm: Optional[bytes]    # 16-bit little-endian mono, or None on failure
    sample_rate: int
    tts_ms: int             # wall time of the Sarvam call (+ decoding)
    error: Optional[str]    # None = ok; else a short code (e.g. "sarvam: http_429 rate_limit_exceeded_error")


def synthesize(text: str, language: Optional[str]) -> Speech:
    """Blocking (HTTP): run it in a thread. Never raises."""
    rate = sample_rate()
    if not tts_enabled():
        return Speech(None, rate, 0, "tts_disabled")
    if not (text or "").strip():
        return Speech(None, rate, 0, "empty_text")
    started = time.perf_counter()

    def done(pcm: Optional[bytes], error: Optional[str]) -> Speech:
        return Speech(pcm, rate, int((time.perf_counter() - started) * 1000), error)

    try:
        audio_b64 = tts_service.synthesize_speech_sarvam(
            text=text, target_language_code=language or DEFAULT_LANGUAGE, speaker=tts_speaker(),
            use_cache=False, raise_errors=True, session=_session())
    except tts_service.SarvamTTSError as err:
        return done(None, f"sarvam: {err}")  # status / provider code only
    except Exception as err:
        return done(None, f"{type(err).__name__}")
    if not audio_b64:
        return done(None, "sarvam_failed")
    try:
        with wave.open(io.BytesIO(base64.b64decode(audio_b64))) as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                return done(None, "unexpected_wav_format")
            if w.getframerate() != rate:
                return done(None, "unexpected_sample_rate")
            pcm = w.readframes(w.getnframes())
    except Exception as err:
        return done(None, f"bad_wav:{type(err).__name__}")
    return done(pcm, None)
