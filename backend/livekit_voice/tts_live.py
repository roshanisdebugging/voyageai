"""Text-to-speech for the LiveKit agent (step 5): the reply text in, 16-bit mono PCM out.

Reuses backend/tts_service.py (the same Sarvam model, voice, pace, sample rate and 480-character cut as the
push-to-talk voice) and voice/tts.py's settings (VOICE_TTS_ENABLED, VOICE_TTS_SPEAKER). Never cached: a reply
can contain the user's own words (use_cache=False: no Redis read or write). One keep-alive HTTP session per
worker process, as for STT. Logs never contain the text or a key.

Step 6 (TTS_STREAM, default on): SpeechStream speaks from Sarvam's HTTP stream (POST /text-to-speech/stream,
linear16 = raw 16-bit PCM, 24000 Hz), so playback starts at the first chunk instead of after the whole reply.
Before any audio, a failure other than 401/402/403/429 falls back once to the REST call above; a break after
audio started keeps what arrived (never replayed). TTS_STREAM=0: only the REST path, exactly as in step 5.
"""
import asyncio
import base64
import io
import os
import sys
import threading
import time
import wave
from dataclasses import dataclass
from typing import Callable, Optional

import aiohttp
import requests
from requests.adapters import HTTPAdapter
from urllib3.exceptions import ProtocolError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # backend/
import tts_service  # noqa: E402  (imports redis_client: the client object only; voice never touches Redis)
from voice.languages import speaker_for_tts_code  # noqa: E402
from voice.tts import tts_enabled, tts_speaker  # noqa: E402

DEFAULT_LANGUAGE = "hi-IN"
STREAM_URL = tts_service.SARVAM_TTS_URL + "/stream"
STREAM_SAMPLE_RATE = 24000          # streaming takes 8000/16000/22050/24000; set explicitly, not from the env
STREAM_TIMEOUT_S = 6.0              # connect, and each read (the first chunk included); as the REST call's timeout
NO_FALLBACK_STATUSES = (401, 402, 403, 429)   # bad key / no credits / rate limited: REST would fail the same way
WARM_URL = "https://api.sarvam.ai/"           # warm-up: opens the connection only; no key, no text, nothing billed


def stream_enabled() -> bool:
    """TTS_STREAM: 1 (default) = HTTP stream; 0 = the step 5 REST path only."""
    return os.getenv("TTS_STREAM", "1").strip() != "0"


def sample_rate() -> int:
    """The rate of the agent's audio track: 24000 when streaming; else the REST rate (SARVAM_TTS_SAMPLE_RATE)."""
    return STREAM_SAMPLE_RATE if stream_enabled() else tts_service.tts_sample_rate()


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
            use_cache=False, raise_errors=True, session=_session(),
            language_speaker=speaker_for_tts_code(language))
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


def new_http_session() -> aiohttp.ClientSession:
    """One per agent session (Speaker owns and closes it): the stream calls reuse its connection."""
    return aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit_per_host=2),
                                 timeout=aiohttp.ClientTimeout(total=None, sock_connect=STREAM_TIMEOUT_S,
                                                               sock_read=STREAM_TIMEOUT_S))


async def warm_up(http: aiohttp.ClientSession) -> Optional[float]:
    """Opens the TLS connection to Sarvam before the first reply: a GET on the host root, WITHOUT the key and
    without text, so nothing can be synthesized or billed. Returns the seconds it took, or None (ignored)."""
    started = time.perf_counter()
    try:
        async with http.get(WARM_URL, timeout=aiohttp.ClientTimeout(total=3)) as r:
            await r.read()
    except asyncio.CancelledError:
        raise
    except Exception:
        return None
    return time.perf_counter() - started


async def _error_code(response: aiohttp.ClientResponse) -> str:
    """The provider's error code only (as tts_service._sarvam_error_code), never its message."""
    try:
        err = (await response.json(content_type=None)).get("error")
        code = err.get("code") if isinstance(err, dict) else None
        return str(code or "")[:40]
    except Exception:
        return ""


class _StreamFailed(Exception):
    def __init__(self, reason: str, fallback: bool):
        super().__init__(reason)
        self.reason, self.fallback = reason, fallback


class SpeechStream:
    """One reply from Sarvam's HTTP stream. run() fills a queue of PCM chunks (always an even number of bytes: an
    odd trailing byte is carried into the next chunk); chunks() yields them as they arrive.

    After run(): error None = complete; else a short code. first_ms = request -> first audio chunk (tts_ms),
    total_ms = request -> last chunk. fallback = "rest" when the stream failed before any audio and the REST call
    spoke instead. broken = the stream broke after audio started: what arrived is played, nothing is replayed.
    Never raises (except CancelledError: the session ended; the HTTP response is closed, so nothing more comes)."""

    def __init__(self, text: str, language: Optional[str], http: aiohttp.ClientSession,
                 rest: Optional[Callable[[str, Optional[str]], "Speech"]] = None):
        self.text, self.language, self.http = text, language or DEFAULT_LANGUAGE, http
        self.rest = rest or synthesize
        self.sample_rate = STREAM_SAMPLE_RATE
        self.error: Optional[str] = None
        self.first_ms: Optional[int] = None
        self.total_ms: Optional[int] = None
        self.audio_bytes = 0
        self.fallback: Optional[str] = None
        self.stream_error: Optional[str] = None   # why the stream failed when the REST fallback spoke
        self.broken = False
        self._answered = False   # a response (any status) came back: never re-sent after that
        self._queue: asyncio.Queue = asyncio.Queue()
        self._first: asyncio.Future = asyncio.get_running_loop().create_future()
        self._started = 0.0

    async def first_audio(self) -> bool:
        """Waits for the first chunk (True) or the end without audio (False: see error)."""
        return await asyncio.shield(self._first)

    async def chunks(self):
        while True:
            chunk = await self._queue.get()
            if chunk is None:
                return
            yield chunk

    def _ms(self) -> int:
        return int((time.perf_counter() - self._started) * 1000)

    def _put(self, chunk: bytes) -> None:
        if not chunk:
            return
        if self.first_ms is None:
            self.first_ms = self._ms()
        self.audio_bytes += len(chunk)
        self._queue.put_nowait(chunk)
        if not self._first.done():
            self._first.set_result(True)

    async def run(self) -> None:
        self._started = time.perf_counter()
        try:
            await self._run()
        finally:   # also on cancel: whoever waits is released
            self.total_ms = self._ms()
            if not self._first.done():
                self._first.set_result(False)
            self._queue.put_nowait(None)

    async def _run(self) -> None:
        if not tts_enabled():
            self.error = "tts_disabled"
            return
        if not (self.text or "").strip():
            self.error = "empty_text"
            return
        api_key = os.getenv("SARVAM_API_KEY") or tts_service.SARVAM_API_KEY
        if not api_key:
            self.error = "sarvam: no_api_key"
            return
        model = tts_service.tts_model()
        speaker = (tts_service.resolve_speaker(tts_speaker(), model, speaker_for_tts_code(self.language))
                   or tts_speaker())   # always sent explicitly
        clean = tts_service.trim_for_tts(self.text, tts_service.VOICE_REPLY_MAX_CHARS)
        if not clean:
            self.error = "sarvam: text_not_speakable"
            return
        try:
            try:
                await self._stream(api_key, model, speaker, clean)
            except (aiohttp.ServerDisconnectedError, aiohttp.ClientOSError) as err:
                if self._answered or isinstance(err, aiohttp.ClientConnectorError):
                    raise
                # The server had closed the idle kept-alive connection before answering (nothing synthesized):
                # once more, on a new connection (as the REST session does).
                await self._stream(api_key, model, speaker, clean)
            if self.audio_bytes == 0:
                raise _StreamFailed("no_audio_in_stream", fallback=True)
        except asyncio.CancelledError:
            raise
        except _StreamFailed as failed:
            if not failed.fallback:
                self.error = f"sarvam: {failed.reason}"
                return
            await self._fall_back(failed.reason)
        except Exception as err:
            reason = f"stream_failed {type(err).__name__}"
            if self.audio_bytes:
                self.broken, self.error = True, f"stream_broken {type(err).__name__}"   # play what arrived
                return
            await self._fall_back(reason)

    async def _stream(self, api_key: str, model: str, speaker: str, clean: str) -> None:
        language = self.language
        for attempt in (1, 2):
            body = {"text": clean, "language_code": language, "model": model, "speaker": speaker,
                    "pitch": 0, "pace": tts_service.tts_pace(), "loudness": 1.5,
                    "speech_sample_rate": STREAM_SAMPLE_RATE, "enable_preprocessing": True,
                    "output_audio_codec": "linear16"}
            async with self.http.post(STREAM_URL, json=body,
                                      headers={"api-subscription-key": api_key}) as response:
                self._answered = True
                if response.status != 200:   # errors come as JSON, never audio: read nothing as PCM
                    reason = f"http_{response.status} {await _error_code(response)}".strip()
                    retry = tts_service._retry_language(model, speaker, language) if response.status == 400 else None
                    if retry and attempt == 1:
                        language = retry
                        continue
                    raise _StreamFailed(reason, fallback=response.status not in NO_FALLBACK_STATUSES)
                carry = b""
                async for chunk in response.content.iter_any():
                    data = carry + chunk
                    even = len(data) - (len(data) % 2)
                    carry = data[even:]
                    self._put(data[:even])
                return   # a final odd byte (half a sample) is dropped

    async def _fall_back(self, reason: str) -> None:
        """Once, before any audio: the step 5 REST call (blocking, in a thread)."""
        self.stream_error = reason
        speech = await asyncio.to_thread(self.rest, self.text, self.language)
        if speech.error or not speech.pcm:
            self.error = speech.error or "sarvam_failed"
            return
        if speech.sample_rate != self.sample_rate:
            self.error = "unexpected_sample_rate"
            return
        self.fallback = "rest"
        self._put(speech.pcm[:len(speech.pcm) - len(speech.pcm) % 2])
