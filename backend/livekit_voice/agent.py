"""LiveKit agent worker (steps 2-5): detect speech with Silero VAD, transcribe it, ask the voice brain, speak the reply.

A separate process, not part of the FastAPI app, with its own venv (see README.md).
Start it with backend/run_livekit_agent.ps1 (or: python livekit_voice/agent.py dev).

For every mic track in the room: audio -> Silero VAD stream -> log
"speech started" / "speech ended (duration X.XX s)". Each kept utterance then goes to
Sarvam speech-to-text (plus OpenAI in parallel with STT_COMPARE=1; stt_compare.py), and the
results are sent to the room as one data message on the topic "transcript".
Step 4: the Sarvam transcript goes to the backend's voice brain (brain_client.py -> /internal/voice/turn),
one turn at a time in speech order (BrainTurns), and the reply goes out on the topic "reply".
Step 5: the reply text is spoken with Sarvam TTS (tts_live.py) on the agent's own audio track (Speaker), one reply at
a time; while it plays (and SPEAK_GUARD_TAIL_S after), new speech is ignored so the agent can't answer itself.
The real app's mic (VITE_VOICE_ENGINE=livekit): the page sends "voice_context" (screen, open trip, location, place
on screen, voice language; hints the backend checks) and "voice_control" (the Confirm card's confirm / cancel,
draft_done); both accepted only from the session's own user. The agent ends the session itself after
IDLE_TIMEOUT_S without speech, after MAX_SESSION_S, or when the brain says rate_limited / demo_limit.
With VOICE_DEBUG_WAV=1 each utterance is saved as recordings/<room>/utt-NNN.wav (+ .txt).
"""

import asyncio
import json
import logging
import os
import time
import wave
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator, Awaitable, Callable, Dict, List, Optional, Tuple

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import AgentServer, AutoSubscribe, JobContext, JobProcess, cli
from livekit.agents.vad import VADEventType
from livekit.plugins import silero

import acks
import brain_client
import tts_live
import stt_compare
from stt_compare import describe, transcribe_both

HERE = Path(__file__).parent
# Same keys file as the backend (LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET).
# A variable already set in the shell wins over .env.
load_dotenv(HERE.parent / ".env")

# ---- Tunable settings -------------------------------------------------------
ACTIVATION_THRESHOLD = 0.6  # silero activation_threshold (deactivation = plugin default, 0.6 - 0.15)
# silero min_silence_duration: silence that ends a turn. A pause this long inside a sentence splits it (measured:
# a gap equal to the setting stays one piece, 0.1 s more splits). VAD_MIN_SILENCE_S=0.9 / 1.1 in backend/.env.
MIN_SILENCE_S = float(os.getenv("VAD_MIN_SILENCE_S", "0.8"))
PREFIX_PADDING_S = 0.5      # silero prefix_padding_duration: audio kept from before speech starts
MAX_SPEECH_S = 29.0         # ours: a longer utterance is closed and a new one starts
                            # (29 + 0.5 s padding stays under Sarvam's 30 s REST limit)
MIN_UTTERANCE_S = 0.5       # ours: filter after "speech ended"; shorter = "dropped (too short)"
# min_speech_duration stays at the plugin default (0.05 s) so "speech started" isn't delayed.
# The plugin's own buffer must hold more than one of our pieces; we never use its copy.
MAX_BUFFERED_SPEECH_S = MAX_SPEECH_S + 5
SAMPLE_RATE = 16000         # mic audio is resampled to this (Silero supports 8k/16k)
DEBUG_WAV = os.getenv("VOICE_DEBUG_WAV", "0") == "1"
RECORDINGS = HERE / "recordings"  # gitignored
TRANSCRIPT_TOPIC = "transcript"   # data message topic the test page listens to
REPLY_TOPIC = "reply"             # the brain's reply (reply_meta) or {"type": "error", "stage": "brain"}
MERGE_WAIT_S = 1.5                # a split piece's text waits for its continuation; sent alone if the VAD
                                  # has been quiet this long without closing a continuation
FRAME_MS = 20                     # agent audio pushed in 20 ms frames (10 ms is 220.5 samples at 22050 Hz)
AGENT_TRACK_NAME = "cruiser-voice"
# Until barge-in (step 7): speech that STARTS while the agent is speaking, or within SPEAK_GUARD_TAIL_S after its
# audio has played out, is ignored (logged), so the agent can't hear itself and answer itself. 1 = on (default).
SPEAK_GUARD = os.getenv("SPEAK_GUARD", "1") != "0"
SPEAK_GUARD_TAIL_S = float(os.getenv("SPEAK_GUARD_TAIL_S", "0.5"))
CONTEXT_TOPIC = "voice_context"   # page -> agent: {type: "voice_context", screen, trip_id, location, ...}
CONTROL_TOPIC = "voice_control"   # page -> agent: confirm / cancel / draft_done; agent -> page: confirm_result,
                                  # session_end
MAX_DATA_BYTES = 2048             # a bigger page message is dropped
MAX_DATA_PER_S = 10               # page messages beyond this many a second are dropped
# Always-on mic safety: the session ends after this long with no speech (and nothing being answered or spoken),
# and after this long in total. The page has its own, slightly longer, backup timers.
IDLE_TIMEOUT_S = float(os.getenv("VOICE_IDLE_TIMEOUT_S", "120"))
MAX_SESSION_S = float(os.getenv("VOICE_MAX_SESSION_S", "600"))
END_SESSION_CODES = ("rate_limited", "demo_limit")  # brain errors after which every further sentence fails too
# Cached acknowledgement (acks.py): if the brain hasn't answered ACK_AFTER_S after the END OF SPEECH (STT time
# included), a short pre-made "Ek second." plays (only when nothing else is playing or waiting). 0 = off. Never
# sooner than ACK_MIN_AFTER_BRAIN_S after the brain call starts (an utterance whose STT was slow, or that waited
# behind an earlier turn). The real reply never waits more than ACK_MAX_DELAY_S for it: when the reply's first
# audio is ready and more ack than that is left, the ack fades out (ACK_FADE_FRAMES x 20 ms) and stops.
# ACK_LEAD_S: ack audio queued ahead of playout (so it can stop).
ACK_AFTER_DEFAULT_S = 1.5
ACK_AFTER_S = float(os.getenv("ACK_AFTER_S", str(ACK_AFTER_DEFAULT_S)))
ACK_MIN_AFTER_BRAIN_S = 0.5
ACK_MAX_DELAY_S = 0.15
ACK_LEAD_S = 0.06
ACK_FADE_FRAMES = 2
# -----------------------------------------------------------------------------

logger = logging.getLogger("cruiser-agent")
server = AgentServer()


def load_vad() -> silero.VAD:
    return silero.VAD.load(
        activation_threshold=ACTIVATION_THRESHOLD,
        min_silence_duration=MIN_SILENCE_S,
        prefix_padding_duration=PREFIX_PADDING_S,
        max_buffered_speech=MAX_BUFFERED_SPEECH_S,
        sample_rate=SAMPLE_RATE,
    )


def prewarm(proc: JobProcess) -> None:
    # Runs once per worker process, before any session: load the model a single time.
    proc.userdata["vad"] = load_vad()


server.setup_fnc = prewarm


@dataclass
class SessionStats:
    audio_s: float = 0.0   # all mic audio received
    speech_s: float = 0.0  # audio the VAD classified as speech (kept utterances only)
    utterances: int = 0    # kept pieces; also numbers the ids utt-001, utt-002, ...
    dropped: int = 0
    stt_seconds: Dict[str, List[float]] = field(default_factory=dict)  # per provider, successes only
    stt_errors: Dict[str, int] = field(default_factory=dict)
    sent_after_s: List[float] = field(default_factory=list)  # "speech ended" -> data message sent
    speaking: bool = False  # the VAD is inside an utterance right now (BrainTurns' merge watchdog reads it)
    brain_s: List[float] = field(default_factory=list)        # agent-side time of each brain call
    reply_after_s: List[float] = field(default_factory=list)  # "speech ended" -> reply sent
    brain_errors: int = 0
    brain_skipped: int = 0  # empty / echo transcripts, or the call already ended
    tts_s: List[float] = field(default_factory=list)              # Sarvam TTS calls that returned audio: time to
                                                                  # the first chunk (REST: the whole call)
    tts_total_s: List[float] = field(default_factory=list)        # ... and to the last chunk
    tts_errors: int = 0
    tts_gaps: int = 0             # streaming: playback ran dry waiting for the next chunk
    tts_fallbacks: int = 0        # streaming failed before audio; the REST call spoke instead
    first_audio_after_s: List[float] = field(default_factory=list)  # "speech ended" -> first agent audio frame
    ignored: int = 0        # utterances ignored by the speak guard
    ack_after_s: List[float] = field(default_factory=list)  # "speech ended" -> ack's first frame (slow turns only)
    ack_delay_ms: List[int] = field(default_factory=list)   # how long each real reply waited for an ack to end
    acks_cut: int = 0       # acks faded out early because the reply was ready

    def summary(self) -> str:
        pct = 100 * self.speech_s / self.audio_s if self.audio_s else 0.0
        return (f"audio {self.audio_s:.2f} s, speech {self.speech_s:.2f} s ({pct:.1f}%), "
                f"silence not sent {self.audio_s - self.speech_s:.2f} s, "
                f"{self.utterances} utterances, {self.dropped} dropped, {self.ignored} ignored (agent speaking)")

    def stt_summary(self) -> str:
        def avg(xs: List[float]) -> str:
            return f"{sum(xs) / len(xs):.2f} s" if xs else "-"
        parts = [f"{name} avg {avg(self.stt_seconds.get(name, []))} "
                 f"({len(self.stt_seconds.get(name, []))} ok, {self.stt_errors.get(name, 0)} errors)"
                 for name in sorted(set(self.stt_seconds) | set(self.stt_errors))]
        return " | ".join(parts + [f"speech ended -> sent avg {avg(self.sent_after_s)}"])

    def brain_summary(self) -> str:
        def avg(xs: List[float]) -> str:
            return f"{sum(xs) / len(xs):.2f} s" if xs else "-"
        return (f"brain avg {avg(self.brain_s)} ({len(self.brain_s)} ok, {self.brain_errors} errors, "
                f"{self.brain_skipped} skipped) | speech ended -> reply sent avg {avg(self.reply_after_s)}")

    def chain_summary(self) -> str:
        """Averages of the whole chain: STT (Sarvam), brain, TTS, and speech ended -> first audio frame."""
        def avg(xs: List[float]) -> str:
            return f"{sum(xs) / len(xs):.2f} s" if xs else "-"
        return (f"stt avg {avg(self.stt_seconds.get('sarvam', []))} | brain avg {avg(self.brain_s)} | "
                f"tts first chunk avg {avg(self.tts_s)} ({len(self.tts_s)} ok, {self.tts_errors} errors), "
                f"done avg {avg(self.tts_total_s)}, {self.tts_gaps} gaps, {self.tts_fallbacks} rest fallbacks | "
                f"total (speech ended -> first audio) avg {avg(self.first_audio_after_s)} | "
                f"acks {len(self.ack_after_s)} (after avg {avg(self.ack_after_s)}, reply delay max "
                f"{max(self.ack_delay_ms) if self.ack_delay_ms else 0} ms, {self.acks_cut} cut)")


@dataclass
class UtteranceSaver:
    """Writes recordings/<room>/utt-001.wav (+ utt-001.txt), ... when enabled."""
    folder: Optional[Path]  # None = saving off

    def save(self, uid: str, pcm: bytes, sample_rate: int) -> Optional[Path]:
        if self.folder is None:
            return None
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.folder / f"{uid}.wav"
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # 16-bit
            wav.setframerate(sample_rate)
            wav.writeframes(pcm)
        return path

    def save_text(self, uid: str, results: Dict[str, Dict]) -> None:
        if self.folder is None:
            return
        self.folder.mkdir(parents=True, exist_ok=True)
        lines = [uid] + [f"{describe(name, r)}  [language {r['language']}]" for name, r in results.items()]
        (self.folder / f"{uid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


# Called for each kept piece: (id, pcm, sample rate, perf_counter() at "speech ended", continues).
# continues=True: a "(max length)" piece, the same utterance goes on in the next piece. Must not block.
OnUtterance = Callable[[str, bytes, int, float, bool], None]


async def run_vad(frames: AsyncIterator[rtc.AudioFrame], vad: silero.VAD,
                  stats: SessionStats, saver: UtteranceSaver,
                  on_utterance: Optional[OnUtterance] = None,
                  ignore: Optional[Callable[[], bool]] = None,
                  activity: Optional[Callable[[], None]] = None) -> None:
    """Push mic frames through one VAD stream and act on its events.
    ignore(): True while the agent is speaking (Speaker.guarded); speech that starts then is ignored entirely.
    activity(): called when the user's (not ignored) speech starts and ends (the idle timer)."""
    stream = vad.stream()

    async def pump() -> None:
        async for frame in frames:
            stats.audio_s += frame.samples_per_channel / frame.sample_rate
            stream.push_frame(frame)
        stream.end_input()  # mic gone: let the VAD finish

    pump_task = asyncio.create_task(pump())

    # Our own copy of the current utterance: the START frames (prefix padding + speech so far),
    # then each analysed window while speaking. Owning it lets us split at MAX_SPEECH_S
    # without resetting the VAD, so no audio is lost at the split.
    buf: list[bytes] = []
    rate = SAMPLE_RATE
    in_speech = False
    ignoring = False  # inside an utterance that started while the agent was speaking
    offset = 0.0  # plugin speech_duration already given to earlier pieces of this utterance

    async def close_piece(duration: float, t: float, why: str = "", continues: bool = False) -> None:
        ended = time.perf_counter()
        stats.utterances += 1
        stats.speech_s += duration
        uid = f"utt-{stats.utterances:03d}"
        pcm = b"".join(buf)
        logger.info("t=%.2fs speech ended%s (duration %.2f s) %s", t, why, duration, uid)
        if on_utterance:
            on_utterance(uid, pcm, rate, ended, continues)  # starts STT in the background; returns at once
        path = await asyncio.to_thread(saver.save, uid, pcm, rate)
        if path:
            logger.info("  saved %s (%.2f s incl. padding)", path.name, len(pcm) / 2 / rate)

    try:
        async for ev in stream:
            if ev.type == VADEventType.START_OF_SPEECH and ignore is not None and ignore():
                ignoring = True
                logger.info("t=%.2fs speech ignored (agent speaking)", ev.timestamp)

            elif ev.type == VADEventType.END_OF_SPEECH and ignoring:
                ignoring = False
                stats.ignored += 1
                logger.info("t=%.2fs ignored speech ended (%.2f s, agent speaking)", ev.timestamp, ev.speech_duration)

            elif ignoring:
                pass

            elif ev.type == VADEventType.START_OF_SPEECH:
                in_speech, offset = True, 0.0
                stats.speaking = True
                if activity:
                    activity()
                rate = ev.frames[0].sample_rate
                buf = [f.data.tobytes() for f in ev.frames]
                logger.info("t=%.2fs speech started", ev.timestamp)

            elif ev.type == VADEventType.INFERENCE_DONE and ev.speaking and in_speech:
                buf.extend(f.data.tobytes() for f in ev.frames)
                if ev.speech_duration - offset >= MAX_SPEECH_S:
                    await close_piece(ev.speech_duration - offset, ev.timestamp, " (max length)", continues=True)
                    offset, buf = ev.speech_duration, []
                    logger.info("t=%.2fs speech started (continues)", ev.timestamp)

            elif ev.type == VADEventType.END_OF_SPEECH and in_speech:
                in_speech = stats.speaking = False
                if activity:
                    activity()
                # Filter on the whole spoken stretch, so the tail of a split utterance is kept.
                if ev.speech_duration < MIN_UTTERANCE_S:
                    stats.dropped += 1
                    logger.info("t=%.2fs dropped (too short, %.2f s)", ev.timestamp, ev.speech_duration)
                else:
                    await close_piece(ev.speech_duration - offset, ev.timestamp)
                buf = []

        # Input ended mid-speech (user left while talking): keep what we have.
        if in_speech and buf:
            await close_piece(len(b"".join(buf)) / 2 / rate, stats.audio_s, " (mic closed)")
    finally:
        stats.speaking = False
        pump_task.cancel()
        await asyncio.gather(pump_task, return_exceptions=True)
        await stream.aclose()


Publish = Callable[[str, str], Awaitable[None]]  # (topic, JSON text)


def _short_str(value, limit: int) -> Optional[str]:
    return value[:limit] if isinstance(value, str) and value else None


def _number(value) -> Optional[float]:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def parse_page_message(data: bytes) -> Optional[Dict]:
    """A page message (voice_context / voice_control) -> a dict of known fields only, or None (dropped).
    Only shape and size here; the backend checks the meaning (trip ownership, location, place) on every use."""
    if len(data) > MAX_DATA_BYTES:
        return None
    try:
        msg = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not isinstance(msg, dict):
        return None
    kind = msg.get("type")
    if kind == "voice_context":
        loc = msg.get("location")
        location = None
        if isinstance(loc, dict) and all(_number(loc.get(k)) is not None for k in ("lat", "lng", "accuracy_m")):
            location = {k: _number(loc[k]) for k in ("lat", "lng", "accuracy_m")}
        place = msg.get("screen_place")
        screen_place = None
        if isinstance(place, dict) and _short_str(place.get("place_id"), 300) and _short_str(place.get("name"), 120):
            screen_place = {"place_id": place["place_id"][:300], "name": place["name"][:120],
                            "address": _short_str(place.get("address"), 200) or ""}
        return {"type": kind, "screen": _short_str(msg.get("screen"), 200),
                "trip_id": _short_str(msg.get("trip_id"), 80),       # a hint: ownership-checked by the backend
                "location": location, "screen_place": screen_place,
                "voice_language": _short_str(msg.get("voice_language"), 16)}
    if kind in ("confirm", "cancel", "draft_done"):
        return {"type": kind, "pending_id": _short_str(msg.get("pending_id"), 40),
                "request_id": _short_str(msg.get("request_id"), 40)}
    return None


def accept_page_packet(packet, user_id: Optional[str], rate: "DataRate") -> Optional[Dict]:
    """A data packet from the page -> its parsed message, or None (dropped, with a log line saying why).
    Only the session's own user (LiveKit sets the sender from the server-signed token), only our two topics, a
    voice_context on its topic and controls on theirs, at most MAX_DATA_PER_S a second."""
    if packet.topic not in (CONTEXT_TOPIC, CONTROL_TOPIC):
        return None
    if packet.participant is None or not user_id or packet.participant.identity != user_id:
        logger.warning("page message dropped (not the session's user)")
        return None
    if not rate.allow():
        logger.warning("page message dropped (too many)")
        return None
    msg = parse_page_message(packet.data)
    if msg is None or (packet.topic == CONTEXT_TOPIC) != (msg["type"] == "voice_context"):
        logger.warning("page message dropped (bad shape)")
        return None
    return msg


class PageContext:
    """The page's latest voice_context. Before the first one: the token's (checked) trip, nothing else."""

    def __init__(self, trip_id: Optional[str]):
        self.current: Dict = {"trip_id": trip_id, "screen": None, "location": None, "screen_place": None,
                              "voice_language": None}

    def update(self, msg: Dict) -> None:
        self.current = {k: msg.get(k) for k in ("trip_id", "screen", "location", "screen_place", "voice_language")}

    def snapshot(self) -> Dict:
        return dict(self.current)


class DataRate:
    """At most `limit` page messages per second; the rest are dropped."""

    def __init__(self, limit: int = MAX_DATA_PER_S):
        self.limit, self.times = limit, []

    def allow(self, now: Optional[float] = None) -> bool:
        now = time.perf_counter() if now is None else now
        self.times = [t for t in self.times if now - t < 1.0]
        if len(self.times) >= self.limit:
            return False
        self.times.append(now)
        return True


@dataclass
class Carry:
    """A "(max length)" piece's transcript, held so its continuation joins it in ONE brain turn."""
    ready: asyncio.Future          # -> (text, ids, audio_ms) once its STT is done ("" if it failed)
    ended: float                   # perf_counter() when that piece ended
    taken: bool = False            # by the continuation, or by the watchdog (sent alone)
    context: Optional[Dict] = None # the page context when that piece ended


@dataclass
class Slot:
    prev: Optional[asyncio.Future]  # the previous utterance's brain stage (None: first)
    done: asyncio.Future            # ours; the next utterance waits for it
    inbound: Optional[Carry]        # a held split piece to put in front of our text
    outbound: Optional[Carry]       # we are a split piece: hold our text for the continuation
    context: Optional[Dict] = None  # the page context when speech ended (screen, trip hint, location, ...)


class BrainTurns:
    """The brain turns of one call: never two at once, always in the order speech ended.

    reserve() runs synchronously when the VAD closes a piece, so slots are chained in speech order even
    though STT results come back in any order. Each turn waits for the previous one (slot.prev) before
    calling the brain, so a later utterance whose STT finished first still waits its turn.
    A split utterance's pieces become one turn: the first piece's text is held (Carry) and joined with
    its continuation's. Safety: if the VAD has been quiet for MERGE_WAIT_S without closing a
    continuation, the held text is sent alone (the continuation normally always comes).
    """

    def __init__(self, call_brain: Callable[[Dict], Awaitable[Dict]], publish: Publish, stats: SessionStats,
                 user_id: Optional[str], trip_id: Optional[str], conversation_id: str,
                 merge_wait_s: float = MERGE_WAIT_S,
                 speak: Optional[Callable[[str, str, Optional[str], float], None]] = None,
                 context: Optional[Callable[[], Dict]] = None,
                 on_error: Optional[Callable[[str], None]] = None,
                 ack: Optional[Callable[[str, str, float], bool]] = None, ack_after_s: float = ACK_AFTER_S):
        self.call_brain, self.publish, self.stats = call_brain, publish, stats
        self.speak = speak              # step 5: (id, reply text, Sarvam language, speech ended), after reply_meta
        self.context = context          # the page context now (PageContext.snapshot); None: the token's trip only
        self.on_error = on_error        # a brain error code (e.g. rate_limited: the session ends)
        self.ack = ack                  # (id, "hi" / "en" / "bn", speech ended) -> True if an ack was queued
        self.ack_after_s = ack_after_s
        self.user_id, self.trip_id, self.conversation_id = user_id, trip_id, conversation_id
        self.merge_wait_s = merge_wait_s
        self.closed = False             # the call ended: queued turns are skipped, not sent to the brain
        self.tasks: set = set()         # watchdogs and their late turns
        self._tail: Optional[asyncio.Future] = None
        self._carry: Optional[Carry] = None
        self._ack_timers: set = set()   # pending _ack_later tasks (stop_acks() cancels them)

    def stop_acks(self) -> int:
        """Barge-in: no ack for the turns already waiting on the brain (their replies still come). Returns how many
        timers were stopped."""
        timers = [t for t in self._ack_timers if not t.done()]
        for timer in timers:
            timer.cancel()
        return len(timers)

    def _next(self) -> Tuple[Optional[asyncio.Future], asyncio.Future]:
        prev, done = self._tail, asyncio.get_running_loop().create_future()
        self._tail = done
        return prev, done

    def busy(self) -> bool:
        """A brain turn is queued or running (the idle timer waits for it)."""
        return self._tail is not None and not self._tail.done()

    def reserve(self, ended: float, continues: bool) -> Slot:
        prev, done = self._next()
        inbound, self._carry = self._carry, None
        if inbound:
            inbound.taken = True
        context = self.context() if self.context else None   # what was on screen when the user stopped speaking
        outbound = None
        if continues:
            outbound = Carry(ready=asyncio.get_running_loop().create_future(), ended=ended, context=context)
            self._carry = outbound
            self._spawn(self._watch(outbound))
        return Slot(prev, done, inbound, outbound, context)

    def _spawn(self, coro) -> None:
        task = asyncio.create_task(coro)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    async def handle(self, slot: Slot, uid: str, text: str, language: Optional[str], audio_ms: int,
                     ended: float) -> None:
        """Called once per piece after its STT (text "" = nothing usable). Always resolves slot.done."""
        ids = [uid]
        try:
            if slot.inbound:  # join the held first part(s) of this utterance
                held_text, held_ids, held_ms = await slot.inbound.ready
                text, ids, audio_ms = " ".join(t for t in (held_text, text) if t), held_ids + ids, held_ms + audio_ms
            if slot.outbound:  # we are a split piece: hand our text on, no brain turn of our own
                slot.outbound.ready.set_result((text, ids, audio_ms))
                if slot.prev:
                    await slot.prev
                return
            await self._turn(slot.prev, text, ids, language, audio_ms, ended, slot.context, own=slot.done)
        finally:
            if slot.outbound and not slot.outbound.ready.done():
                slot.outbound.ready.set_result(("", ids, audio_ms))
            if not slot.done.done():
                slot.done.set_result(None)

    async def _watch(self, carry: Carry) -> None:
        text, ids, audio_ms = await carry.ready
        quiet = 0.0
        while not carry.taken:
            await asyncio.sleep(0.1)
            quiet = 0.0 if self.stats.speaking else quiet + 0.1
            if quiet >= self.merge_wait_s and not carry.taken:
                carry.taken = True
                if self._carry is carry:
                    self._carry = None
                logger.info("%s: no continuation within %.1f s, sending the held part alone", ids[-1], self.merge_wait_s)
                prev, done = self._next()
                try:
                    await self._turn(prev, text, ids, None, audio_ms, carry.ended, carry.context, own=done)
                finally:
                    done.set_result(None)

    async def _send(self, message: Dict, rid: str) -> bool:
        try:
            await self.publish(REPLY_TOPIC, json.dumps(message, ensure_ascii=False))
            return True
        except Exception as err:  # e.g. the room already closed
            logger.warning("%s reply not sent (%s)", rid, type(err).__name__)
            return False

    def _ack_language(self, language: Optional[str], context: Optional[Dict]) -> str:
        """The ack's language: the voice language chosen on the page, else this utterance's STT language."""
        chosen = str((context or {}).get("voice_language") or "").lower()
        if chosen in ("hi", "en", "bn"):
            return chosen
        code = (language or "").lower()
        return "en" if code.startswith("en") else "bn" if code.startswith("bn") else "hi"

    async def _ack_later(self, rid: str, lang: str, ended: float, own: Optional[asyncio.Future]) -> None:
        """ack_after_s after the end of speech with no brain answer: queue the cached ack, only if the user isn't
        speaking, no later utterance is waiting (this turn is the last one reserved) and the call is on. The Speaker
        adds: nothing playing or queued."""
        # From the end of speech (not the brain call); never sooner than ACK_MIN_AFTER_BRAIN_S after the brain
        # call starts (an utterance that waited behind an earlier turn).
        await asyncio.sleep(max(ACK_MIN_AFTER_BRAIN_S, ended + self.ack_after_s - time.perf_counter()))
        if self.closed or self.stats.speaking or own is None or self._tail is not own or self._carry is not None:
            return
        self.ack(rid, lang, ended)

    async def _turn(self, prev: Optional[asyncio.Future], text: str, ids: List[str], language: Optional[str],
                    audio_ms: int, ended: float, context: Optional[Dict] = None,
                    own: Optional[asyncio.Future] = None) -> None:
        rid = ids[-1]  # the row of the last piece on the page
        waited_from = time.perf_counter()
        if prev:
            await prev  # one brain call at a time, in speech order
        waited = time.perf_counter() - waited_from
        if self.closed or not text.strip() or not self.user_id:
            self.stats.brain_skipped += 1
            why = "call ended" if self.closed else ("no user in dispatch metadata" if text.strip() else "empty transcript")
            logger.info("%s brain skipped (%s)", rid, why)
            if not self.closed:
                await self._send({"type": "turn_skipped", "id": rid}, rid)   # the page stops showing "thinking"
            return
        payload = {"user_id": self.user_id, "conversation_id": self.conversation_id, "utterance_id": "+".join(ids),
                   "text": text, "language": language, "trip_id": self.trip_id, "audio_ms": audio_ms}
        if context is not None:   # the page's hints; the backend checks each (trip ownership, location, place)
            payload.update({"trip_id": context.get("trip_id"), "screen": context.get("screen"),
                            "location": context.get("location"), "screen_place": context.get("screen_place"),
                            "voice_language": context.get("voice_language")})
        started = time.perf_counter()
        ack_timer = (asyncio.create_task(self._ack_later(rid, self._ack_language(language, context), ended, own))
                     if self.ack and self.ack_after_s > 0 else None)
        if ack_timer:
            self._ack_timers.add(ack_timer)
            ack_timer.add_done_callback(self._ack_timers.discard)
        try:
            body = await self.call_brain(payload)
        except Exception as err:
            if ack_timer:
                ack_timer.cancel()
            self.stats.brain_errors += 1
            code = err.code if isinstance(err, brain_client.BrainError) else f"exception:{type(err).__name__}"
            logger.warning("%s brain failed (%s) after %.2f s", rid, code, time.perf_counter() - started)
            message = getattr(err, "message", None)
            await self._send({"type": "error", "id": rid, "stage": "brain", "code": code,
                              **({"message": message} if message else {})}, rid)
            if self.on_error:
                self.on_error(code)
            return
        brain_s = time.perf_counter() - started
        if ack_timer:
            ack_timer.cancel()   # answered in time: no ack (an ack already queued plays; the reply follows it)
        message = {"type": "reply_meta", "id": rid, **({"ids": ids} if len(ids) > 1 else {}), **body["reply"]}
        if await self._send(message, rid):
            after = time.perf_counter() - ended
            self.stats.brain_s.append(brain_s)
            self.stats.reply_after_s.append(after)
            backend_s, pre_s = body.get("brain_ms", 0) / 1000, body.get("pre_ms", 0) / 1000
            logger.info("%s brain %.2f s (backend %.2f s + checks %.2f s, hop %.2f s, waited %.2f s) | "
                        "speech ended -> reply sent %.2f s | %s", rid, brain_s, backend_s, pre_s,
                        max(0.0, brain_s - backend_s - pre_s), waited, after, body["reply"].get("action"))
            reply_text = body["reply"].get("reply_text") or ""
            if self.speak and reply_text.strip():
                self.speak(rid, reply_text, body.get("tts_language"), ended)  # the text is already on the page


@dataclass
class _Ack:
    """A cached acknowledgement in the Speaker's queue: ready PCM, no TTS call."""
    pcm: bytes
    rate: int


def _faded(frame: rtc.AudioFrame, index: int, count: int) -> rtc.AudioFrame:
    """Frame `index` of a `count`-frame linear fade-out (no click when an ack stops early)."""
    import array
    samples = array.array("h")
    samples.frombytes(bytes(frame.data))   # memoryview of int16 -> its raw bytes
    n = len(samples)
    for k in range(n):
        gain = 1.0 - (index * n + k + 1) / (count * n)
        samples[k] = int(samples[k] * max(0.0, gain))
    return rtc.AudioFrame(samples.tobytes(), frame.sample_rate, 1, frame.samples_per_channel)


def pcm_frames(pcm: bytes, sample_rate: int, frame_ms: int = FRAME_MS):
    """16-bit mono PCM -> AudioFrames of frame_ms (the last one padded with silence)."""
    n = sample_rate * frame_ms // 1000
    step = n * 2
    for i in range(0, len(pcm), step):
        chunk = pcm[i:i + step]
        if len(chunk) < step:
            chunk += b"\0" * (step - len(chunk))
        yield rtc.AudioFrame(chunk, sample_rate, 1, n)


class Speaker:
    """The agent's voice: one audio track for the whole session; replies spoken one at a time, in order.

    say() starts TTS at once (it can overlap an earlier reply's playback); playback waits its turn. For each reply
    a data message {"type": "reply_audio", "id", "tts_ms", "tts_error"} goes out on the "reply" topic just before
    its first frame, or at once if TTS failed (the text reply was already sent; the session carries on).
    guarded() is True while frames play and for tail_s after playout, when guard is on (SPEAK_GUARD).

    Step 6, streaming (TTS_STREAM, default on): each reply is a tts_live.SpeechStream and plays from its first
    chunk; tts_ms = time to the first chunk, and reply_audio_done carries tts_total_ms. At most MAX_STREAMS
    streams are open at once (the one playing + the next one buffering); later replies start theirs in turn.
    close() cancels every open stream and never starts a queued one. Streaming off: exactly the step 5 path.

    Step 7, interrupt() (barge-in; nothing calls it unless BARGE_IN=1): stops the reply or ack playing now, empties the
    track's queue, cancels every Sarvam stream, drops the replies waiting to be spoken. Each dropped or cut reply gets
    reply_audio_done with interrupted: true and played_ms (audio actually played: captured minus what was still
    queued) / total_ms (null while the stream was still arriving). The session carries on.
    """

    MAX_STREAMS = 2
    GAP_SLACK_S = 0.02   # a wait for the next chunk longer than the audio still queued (+ this) is a gap

    def __init__(self, source, publish: Publish, stats: SessionStats,
                 synth: Callable[[str, Optional[str]], "tts_live.Speech"] = tts_live.synthesize,
                 guard: bool = SPEAK_GUARD, tail_s: float = SPEAK_GUARD_TAIL_S,
                 streaming: Optional[bool] = None, open_stream: Optional[Callable] = None):
        self.source, self.publish, self.stats, self.synth = source, publish, stats, synth
        self.guard, self.tail_s = guard, tail_s
        self.streaming = tts_live.stream_enabled() if streaming is None else streaming
        self.open_stream = open_stream or tts_live.SpeechStream   # (text, language, http session) -> stream
        self.playing = False
        self.guard_until = 0.0
        self.closed = False
        self.pending = 0                # replies queued and not yet spoken (or failed)
        self._queue: asyncio.Queue = asyncio.Queue()
        self._http = None               # one aiohttp session per agent session (streaming), made on first use
        self._waiting: deque = deque()  # streams made but not started (over MAX_STREAMS)
        self._started: set = set()      # streams started and not yet finished playing (or dropped)
        self._stream_tasks: set = set()
        self._current: Optional[asyncio.Task] = None   # the item being played (interrupt() cancels it)
        self._now: Optional[Dict] = None               # its rid, kind, samples captured, sample rate, end sent
        self._reply_ready: Optional[Callable[[], bool]] = None   # the newest reply: is its first audio ready?
        self._task = asyncio.create_task(self._run())

    def _http_session(self):
        if self._http is None:
            self._http = tts_live.new_http_session()
        return self._http

    async def warm(self) -> None:
        """Streaming: open the connection to Sarvam before the first reply (nothing synthesized or billed)."""
        if not self.streaming or self.closed:
            return
        took = await tts_live.warm_up(self._http_session())
        logger.info("tts warm-up: %s", f"connection open in {took:.2f} s" if took is not None else "failed (ignored)")

    @property
    def _open(self) -> int:
        return len(self._started)

    def _start_streams(self) -> None:
        while self._waiting and self._open < self.MAX_STREAMS and not self.closed:
            stream = self._waiting.popleft()
            self._started.add(stream)
            task = asyncio.create_task(stream.run())
            self._stream_tasks.add(task)
            task.add_done_callback(self._stream_tasks.discard)

    def guarded(self) -> bool:
        return self.guard and (self.playing or time.perf_counter() < self.guard_until)

    def busy(self) -> bool:
        """A reply is being made or spoken (the idle timer waits for it)."""
        return self.playing or self.pending > 0

    def say(self, rid: str, text: str, language: Optional[str], ended: float) -> None:
        if self.closed:
            return
        if self.streaming:
            stream = self.open_stream(text, language, self._http_session())
            self.pending += 1
            self._waiting.append(stream)
            self._reply_ready = lambda: (getattr(stream, "first_ms", None) is not None
                                         or getattr(stream, "total_ms", None) is not None)
            self._queue.put_nowait((rid, ended, stream))
            self._start_streams()
            return
        tts = asyncio.ensure_future(asyncio.to_thread(self.synth, text, language))
        self.pending += 1
        self._reply_ready = tts.done
        self._queue.put_nowait((rid, ended, tts))

    def ack(self, rid: str, pcm: bytes, rate: int, ended: float) -> bool:
        """Queues a cached acknowledgement (bytes, no TTS) if nothing is playing or queued. The reply queued after it
        plays only once it ends (never mixed); see _play_ack for how short that wait is kept."""
        if self.closed or not pcm or self.busy():
            return False
        self._reply_ready = None
        self.pending += 1
        self._queue.put_nowait((rid, ended, _Ack(pcm, rate)))
        return True

    async def idle(self) -> None:
        """Waits until every queued reply has been spoken (tests, shutdown)."""
        await self._queue.join()

    async def _send(self, message: Dict, rid: str) -> None:
        try:
            await self.publish(REPLY_TOPIC, json.dumps(message))
        except Exception as err:  # e.g. the room already closed
            logger.warning("%s reply_audio not sent (%s)", rid, type(err).__name__)

    async def _play_item(self, rid: str, ended: float, tts) -> None:
        if isinstance(tts, _Ack):
            await self._play_ack(rid, ended, tts)
        elif self.streaming:
            await self._speak_stream(rid, ended, tts)
        else:
            await self._speak(rid, ended, tts)

    async def _run(self) -> None:
        while True:
            rid, ended, tts = await self._queue.get()
            self._now = {"rid": rid, "item": tts, "ack": isinstance(tts, _Ack), "samples": 0, "rate": 0,
                         "end_sent": False}
            sub = asyncio.create_task(self._play_item(rid, ended, tts))
            self._current = sub
            try:
                await asyncio.wait({sub})   # never raises: interrupt() may cancel sub, the loop carries on
                if not sub.cancelled() and sub.exception() is not None:
                    logger.warning("%s speaking failed (%s)", rid, type(sub.exception()).__name__)
            except asyncio.CancelledError:   # close()
                sub.cancel()
                raise
            finally:
                self._current, self._now = None, None
                self.pending -= 1
                self._queue.task_done()

    def _captured(self, frame) -> None:
        """Counts the samples of the item playing now pushed to the track (interrupt() derives played_ms)."""
        if self._now is not None:
            self._now["samples"] += frame.samples_per_channel
            self._now["rate"] = frame.sample_rate

    def _end_sent(self) -> None:
        if self._now is not None:
            self._now["end_sent"] = True

    @staticmethod
    def _total_samples(item) -> Optional[int]:
        """The whole reply's length in samples, if known now (a stream still arriving: None)."""
        if isinstance(item, _Ack):
            return len(item.pcm) // 2
        if hasattr(item, "audio_bytes"):   # a SpeechStream: complete once run() has finished
            return item.audio_bytes // 2 if item.total_ms is not None else None
        if isinstance(item, asyncio.Future) and item.done() and not item.cancelled() and item.exception() is None:
            speech = item.result()
            return len(speech.pcm) // 2 if speech.pcm else 0
        return None

    async def interrupt(self) -> Optional[Dict]:
        """Barge-in: stop speaking now. Order: empty the track's queue (the sound stops), cancel every Sarvam stream,
        drop the queued replies and any ack, cancel the item playing, then tell the page (reply_audio_done,
        interrupted: true) for each reply that was cut or dropped. Returns what was stopped (rid, played_ms,
        total_ms, dropped, stop_ms = call -> queue cleared, done_ms = call -> all cancelled and sent), or None when
        nothing was playing or waiting. Never closes the session."""
        if self.closed:
            return None
        t0 = time.perf_counter()
        now, cur = self._now, self._current
        queued = getattr(self.source, "queued_duration", 0.0)
        try:
            self.source.clear_queue()
        except Exception:
            pass
        stop_ms = (time.perf_counter() - t0) * 1000
        played_ms = total_ms = None
        if now is not None and now["rate"]:
            played_ms = max(0, int(now["samples"] * 1000 / now["rate"] - queued * 1000))
        if now is not None:
            total = self._total_samples(now["item"])
            rate = now["rate"] or getattr(now["item"], "sample_rate", 0)
            total_ms = int(total * 1000 / rate) if total is not None and rate else None
        # Nothing more is fetched or billed; the replies waiting to be spoken are dropped.
        tasks = list(self._stream_tasks)
        for task in tasks:
            task.cancel()
        self._waiting.clear()
        dropped: List[str] = []
        while True:
            try:
                rid, _ended, item = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            self._started.discard(item)
            if isinstance(item, asyncio.Future):
                item.cancel()
            if not isinstance(item, _Ack):
                dropped.append(rid)
            self.pending -= 1
            self._queue.task_done()
        live = cur is not None and not cur.done()
        if live:
            cur.cancel()
        self._reply_ready = None
        self.playing = False
        await asyncio.gather(*([cur] if live else []), *tasks, return_exceptions=True)
        self.playing = False
        self.guard_until = 0.0   # after the cut item's own finally (which sets a tail): the user is speaking
        cut = now is not None and live and not now["ack"] and not now["end_sent"]
        for rid, played in ([(now["rid"], played_ms)] if cut else []) + [(r, 0) for r in dropped]:
            await self._send({"type": "reply_audio_done", "id": rid, "interrupted": True, "played_ms": played or 0,
                              "total_ms": total_ms if rid == (now or {}).get("rid") else None}, rid)
        if not live and not dropped and not tasks:
            return None
        result = {"rid": now["rid"] if now else None, "ack": bool(now and now["ack"]), "played_ms": played_ms,
                  "total_ms": total_ms, "dropped": dropped, "stop_ms": round(stop_ms, 2),
                  "done_ms": round((time.perf_counter() - t0) * 1000, 2)}
        logger.info("interrupted %s%s: played %s of %s ms, %d queued dropped | queue cleared in %.2f ms, all stopped "
                    "in %.2f ms", result["rid"], " (ack)" if result["ack"] else "", played_ms, total_ms, len(dropped),
                    stop_ms, result["done_ms"])
        return result

    async def _play_ack(self, rid: str, ended: float, ack: "_Ack") -> None:
        """Plays the ack with at most ACK_LEAD_S queued ahead, checking every 10 ms whether the reply's first audio
        is ready. Ready with more than ACK_MAX_DELAY_S of ack left: fade out over ACK_FADE_FRAMES frames and stop.
        ack_delay_ms = how long the ready reply waited for the ack to end (0 if it wasn't ready by then)."""
        frames = list(pcm_frames(ack.pcm, ack.rate))
        frame_s = FRAME_MS / 1000
        ready_at: Optional[float] = None
        cut = False

        def check_ready() -> None:
            nonlocal ready_at
            if ready_at is None and self._reply_ready is not None and self._reply_ready():
                ready_at = time.perf_counter()

        self.playing = True
        try:
            for i, frame in enumerate(frames):
                if self.closed:
                    return
                check_ready()
                if ready_at is not None:
                    left = (len(frames) - i) * frame_s + getattr(self.source, "queued_duration", 0.0)
                    if left > ACK_MAX_DELAY_S:
                        for j, tail in enumerate(frames[i:i + ACK_FADE_FRAMES]):
                            await self.source.capture_frame(_faded(tail, j, ACK_FADE_FRAMES))
                        if i == 0:
                            self.stats.ack_after_s.append(time.perf_counter() - ended)
                        cut = True
                        break
                await self.source.capture_frame(frame)
                self._captured(frame)
                if i == 0:
                    self.stats.ack_after_s.append(time.perf_counter() - ended)
                while getattr(self.source, "queued_duration", 0.0) > ACK_LEAD_S and not self.closed:
                    await asyncio.sleep(0.01)
                    check_ready()
            while getattr(self.source, "queued_duration", 0.0) > 0 and not self.closed:   # the ack's last frames
                await asyncio.sleep(0.01)
                check_ready()
            if self.closed:
                return
            await self.source.wait_for_playout()
            done = time.perf_counter()
            check_ready()
            delay_ms = int(max(0.0, done - ready_at) * 1000) if ready_at is not None else 0
            self.stats.ack_delay_ms.append(delay_ms)
            self.stats.acks_cut += int(cut)
            logger.info("%s ack played (%.2f s of audio%s) | speech ended -> ack %.2f s | ack_delay_ms=%d", rid,
                        len(ack.pcm) / 2 / ack.rate, ", faded out: reply ready" if cut else "",
                        self.stats.ack_after_s[-1] if self.stats.ack_after_s else 0.0, delay_ms)
        finally:
            self.playing = False
            self.guard_until = time.perf_counter() + self.tail_s

    async def _speak(self, rid: str, ended: float, tts: asyncio.Future) -> None:
        speech = await tts
        if self.closed:
            return
        message = {"type": "reply_audio", "id": rid, "tts_ms": speech.tts_ms, "tts_error": speech.error}
        if speech.error or not speech.pcm:
            if speech.error not in ("tts_disabled", "empty_text"):
                self.stats.tts_errors += 1
            logger.warning("%s tts failed (%s) after %.2f s; the text reply stands", rid, speech.error,
                           speech.tts_ms / 1000)
            await self._send(message, rid)
            return
        self.stats.tts_s.append(speech.tts_ms / 1000)
        self.stats.tts_total_s.append(speech.tts_ms / 1000)   # REST: first audio = the whole call
        await self._send(message, rid)
        self.playing = True
        try:
            first = True
            for frame in pcm_frames(speech.pcm, speech.sample_rate):
                if self.closed:
                    break
                await self.source.capture_frame(frame)
                self._captured(frame)
                if first:
                    first = False
                    after = time.perf_counter() - ended
                    self.stats.first_audio_after_s.append(after)
                    logger.info("%s tts %.2f s (%.2f s of audio) | speech ended -> first audio %.2f s", rid,
                                speech.tts_ms / 1000, len(speech.pcm) / 2 / speech.sample_rate, after)
            if not self.closed:
                await self.source.wait_for_playout()
                self._end_sent()
                await self._send({"type": "reply_audio_done", "id": rid}, rid)   # the page: back to "listening"
        finally:
            self.playing = False
            self.guard_until = time.perf_counter() + self.tail_s

    async def _speak_stream(self, rid: str, ended: float, stream) -> None:
        try:
            has_audio = await stream.first_audio()
            if self.closed:
                return
            if not has_audio:
                error = stream.error or "no_audio"
                if error not in ("tts_disabled", "empty_text"):
                    self.stats.tts_errors += 1
                logger.warning("%s tts failed (%s) after %.2f s%s; the text reply stands", rid, error,
                               (stream.total_ms or 0) / 1000,
                               f" (stream: {stream.stream_error})" if stream.stream_error else "")
                await self._send({"type": "reply_audio", "id": rid, "tts_ms": stream.total_ms or 0,
                                  "tts_error": error}, rid)
                return
            self.stats.tts_s.append(stream.first_ms / 1000)
            if stream.fallback:
                self.stats.tts_fallbacks += 1
                logger.warning("%s tts stream failed (%s); spoken from the REST call", rid, stream.stream_error)
            await self._send({"type": "reply_audio", "id": rid, "tts_ms": stream.first_ms, "tts_error": None}, rid)
            await self._play_stream(rid, ended, stream)
        finally:
            self._started.discard(stream)
            self._start_streams()

    async def _play_stream(self, rid: str, ended: float, stream) -> None:
        rate = stream.sample_rate
        step = rate * FRAME_MS // 1000 * 2
        rest, gaps, after = b"", 0, None
        self.playing = True
        try:
            chunks = stream.chunks().__aiter__()
            while not self.closed:
                queued, waited_from = getattr(self.source, "queued_duration", 0.0), time.perf_counter()
                try:
                    chunk = await chunks.__anext__()
                except StopAsyncIteration:
                    break
                if after is not None and time.perf_counter() - waited_from > queued + self.GAP_SLACK_S:
                    gaps += 1   # the track ran dry before this chunk came
                data = rest + chunk
                full = len(data) - len(data) % step
                rest = data[full:]
                for frame in pcm_frames(data[:full], rate):
                    if self.closed:
                        break
                    await self.source.capture_frame(frame)
                    self._captured(frame)
                    if after is None:
                        after = time.perf_counter() - ended
                        self.stats.first_audio_after_s.append(after)
            if rest and not self.closed:
                for frame in pcm_frames(rest, rate):   # the last frame, padded with silence
                    await self.source.capture_frame(frame)
                    self._captured(frame)
            if self.closed:
                return
            await self.source.wait_for_playout()
            self.stats.tts_total_s.append((stream.total_ms or 0) / 1000)
            self.stats.tts_gaps += gaps
            if stream.broken:   # played what arrived; never replayed
                self.stats.tts_errors += 1
            logger.info("%s tts first chunk %.2f s, done %.2f s (%.2f s of audio), %d gaps%s%s | "
                        "speech ended -> first audio %.2f s", rid, stream.first_ms / 1000,
                        (stream.total_ms or 0) / 1000, stream.audio_bytes / 2 / rate, gaps,
                        " (REST fallback)" if stream.fallback else "",
                        f", broken: {stream.error}" if stream.broken else "", after or 0.0)
            self._end_sent()
            await self._send({"type": "reply_audio_done", "id": rid, "tts_total_ms": stream.total_ms,
                              **({"tts_error": stream.error} if stream.broken else {})}, rid)
        finally:
            self.playing = False
            self.guard_until = time.perf_counter() + self.tail_s

    async def close(self) -> None:
        """The session is over: stop playback, cancel every open stream (nothing more is fetched or billed), never
        start a queued one, close the HTTP session. Safe to call twice."""
        self.closed = True
        self.playing = False
        try:
            self.source.clear_queue()
        except Exception:
            pass
        self._waiting.clear()
        streams = list(self._stream_tasks)
        for task in streams:
            task.cancel()
        current = self._current
        if current is not None:
            current.cancel()
        self._task.cancel()
        await asyncio.gather(self._task, *([current] if current is not None else []), *streams,
                             return_exceptions=True)
        if self._http is not None:
            http, self._http = self._http, None
            await http.close()


class SessionLimits:
    """Always-on mic safety. check() -> "max_length" after max_s in total; "idle" after idle_s with no speech and
    nothing being answered or spoken (busy() keeps the session alive); else None."""

    def __init__(self, busy: Callable[[], bool], idle_s: float = IDLE_TIMEOUT_S, max_s: float = MAX_SESSION_S,
                 now: Callable[[], float] = time.perf_counter):
        self.busy, self.idle_s, self.max_s, self.now = busy, idle_s, max_s, now
        self.started = self.last = now()

    def touch(self) -> None:
        self.last = self.now()

    def check(self) -> Optional[str]:
        t = self.now()
        if t - self.started >= self.max_s:
            return "max_length"
        if self.busy():
            self.last = t
            return None
        return "idle" if t - self.last >= self.idle_s else None


async def handle_control(msg: Dict, user_id: str, conversation_id: str, context: Dict,
                         call_control: Callable[[Dict], Awaitable[Dict]], publish: Publish) -> None:
    """The Confirm card's confirm / cancel, or draft_done -> /internal/voice/control; the confirm_result (the same
    shape as /ws/voice's) goes back on voice_control with the page's request_id."""
    kind = msg["type"]
    payload = {"user_id": user_id, "conversation_id": conversation_id, "kind": kind,
               "pending_id": msg.get("pending_id"), "trip_id": context.get("trip_id"),
               "voice_language": context.get("voice_language")}
    try:
        result = await call_control(payload)
    except Exception as err:
        code = err.code if isinstance(err, brain_client.BrainError) else f"exception:{type(err).__name__}"
        logger.warning("control %s failed (%s)", kind, code)
        result = {"type": "confirm_result", "pending_id": msg.get("pending_id"), "ok": False,
                  "reply_text": "Couldn't do that right now. Please try again.", "ui_actions": []}
    if kind == "draft_done":
        logger.info("control draft_done")
        return
    logger.info("control %s ok=%s", kind, result.get("ok"))
    try:
        await publish(CONTROL_TOPIC, json.dumps({**result, "request_id": msg.get("request_id")}, ensure_ascii=False))
    except Exception as err:  # e.g. the room already closed
        logger.warning("control %s result not sent (%s)", kind, type(err).__name__)


async def transcribe_and_send(uid: str, pcm: bytes, ended: float, stats: SessionStats,
                              saver: UtteranceSaver, publish: Publish,
                              slot: Optional[Slot] = None, turns: Optional[BrainTurns] = None) -> None:
    """STT (both providers with STT_COMPARE=1) -> one log line, one transcript message, the .txt when
    saving; then the Sarvam text goes to the brain in order (turns)."""
    text, language = "", None
    try:
        results = await transcribe_both(pcm)
        logger.info("%s %s", uid, " | ".join(describe(name, r) for name, r in results.items()))
        for name, r in results.items():
            if r["error"]:
                stats.stt_errors[name] = stats.stt_errors.get(name, 0) + 1
            else:
                stats.stt_seconds.setdefault(name, []).append(r["seconds"])
        sarvam = results.get("sarvam") or {}
        if not sarvam.get("error") and not sarvam.get("echo"):
            text, language = sarvam.get("text") or "", sarvam.get("language")
        message = json.dumps({"type": "transcript", "id": uid, "results": results}, ensure_ascii=False)
        try:
            await publish(TRANSCRIPT_TOPIC, message)
            stats.sent_after_s.append(time.perf_counter() - ended)
        except Exception as err:  # e.g. the room already closed
            logger.warning("%s transcript not sent (%s)", uid, type(err).__name__)
        await asyncio.to_thread(saver.save_text, uid, results)
    finally:  # the brain stage always runs, so the chain of turns never stalls
        if turns and slot:
            await turns.handle(slot, uid, text, language, len(pcm) * 1000 // (2 * SAMPLE_RATE), ended)


async def mic_frames(track: rtc.Track) -> AsyncIterator[rtc.AudioFrame]:
    stream = rtc.AudioStream(track, sample_rate=SAMPLE_RATE, num_channels=1)
    try:
        async for event in stream:
            yield event.frame
    finally:
        await stream.aclose()


@server.rtc_session(agent_name="cruiser-agent")
async def entrypoint(ctx: JobContext):
    vad: silero.VAD = ctx.proc.userdata["vad"]  # loaded once in prewarm
    room_name = ctx.room.name
    stats = SessionStats()
    saver = UtteranceSaver(RECORDINGS / room_name if DEBUG_WAV else None)
    started: set[str] = set()  # track sids already being processed
    tasks: set[asyncio.Task] = set()
    stt_tasks: set[asyncio.Task] = set()

    # Who and which trip: from the dispatch metadata our token route signed (user and ownership already
    # checked there, and checked again by the backend on every turn). Never from the browser.
    try:
        meta = json.loads(ctx.job.metadata or "{}")
    except ValueError:
        meta = {}
    user_id, trip_id = meta.get("user_id"), meta.get("trip_id")
    logger.info("session %s: user %s, trip %s", room_name, "set" if user_id else "MISSING", "set" if trip_id else "none")

    async def publish(topic: str, message: str) -> None:
        await ctx.room.local_participant.publish_data(message, reliable=True, topic=topic)

    async def call_brain(payload: Dict) -> Dict:
        return await asyncio.to_thread(brain_client.call_turn, payload)

    async def warm_sarvam() -> None:
        try:   # keyless GET on the STT keep-alive session (nothing billed); warm_sarvam itself never raises
            res = await asyncio.to_thread(stt_compare.warm_sarvam)
            logger.info("sarvam warm-up: %s ms (%s)", res.get("ms"), res.get("status") or res.get("error"))
        except Exception as err:   # never stops the session
            logger.info("sarvam warm-up failed (%s; ignored)", type(err).__name__)

    async def warm_backend() -> None:
        sarvam = asyncio.create_task(warm_sarvam())   # alongside the backend warm-up, not after it
        try:
            body = await asyncio.to_thread(brain_client.warm)
            logger.info("backend warm-up: %s ms (openai %s, db %s ms, redis %s ms)", body.get("ms"), body.get("openai"),
                        body.get("db_ms"), body.get("redis_ms"))
        except Exception as err:   # never stops the session
            logger.info("backend warm-up failed (%s; ignored)", getattr(err, "code", type(err).__name__))
        await sarvam

    # Step 5: the agent's voice. The source and track are made once per session (published after connect).
    source = rtc.AudioSource(tts_live.sample_rate(), 1)
    speaker = Speaker(source, publish, stats)
    logger.info("tts: %s", "HTTP stream (24000 Hz)" if speaker.streaming else "REST")
    page = PageContext(trip_id)   # the page's voice_context (hints); until the first one, the token's trip
    ending: Dict[str, Optional[str]] = {"reason": None}

    def on_brain_error(code: str) -> None:
        if code in END_SESSION_CODES:   # every further sentence would fail too (and still cost STT)
            spawn(end_session(code))

    # Cached acknowledgements (acks.py): files only, read once per session; a missing one = no ack in that language.
    ack_audio = acks.load(source.sample_rate) if ACK_AFTER_S > 0 else {}

    def play_ack(rid: str, lang: str, ended: float) -> bool:
        pcm = ack_audio.get(lang) or ack_audio.get("hi")
        return bool(pcm) and speaker.ack(rid, pcm, source.sample_rate, ended)

    turns = BrainTurns(call_brain, publish, stats, user_id, trip_id, conversation_id=room_name, speak=speaker.say,
                       context=page.snapshot, on_error=on_brain_error, ack=play_ack if ack_audio else None)
    logger.info("ack after %.1f s from end of speech (default %.1f; min %.1f s after the brain call starts): %s | "
                "VAD min silence %.2f s", ACK_AFTER_S, ACK_AFTER_DEFAULT_S, ACK_MIN_AFTER_BRAIN_S,
                ", ".join(sorted(ack_audio)) or "off", MIN_SILENCE_S)
    controls: set[asyncio.Task] = set()
    limits = SessionLimits(busy=lambda: stats.speaking or turns.busy() or speaker.busy() or bool(controls))
    data_rate = DataRate()

    def spawn(coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        tasks.add(task)
        task.add_done_callback(tasks.discard)
        return task

    async def end_session(reason: str) -> None:
        """Tell the page why (it shows it), then close the room for everyone (the mic stops) and finish."""
        if ending["reason"]:
            return
        ending["reason"] = reason
        logger.info("session %s: ending (%s)", room_name, reason)
        try:
            await ctx.room.local_participant.publish_data(json.dumps({"type": "session_end", "reason": reason}),
                                                          reliable=True, topic=CONTROL_TOPIC)
        except Exception:
            pass
        await speaker.close()   # stop speaking and cancel any open TTS stream now (nothing billed after this)
        await asyncio.sleep(0.5)   # let session_end arrive before the room goes
        try:
            await ctx.delete_room()
        except Exception as err:
            logger.warning("session %s: room not deleted (%s)", room_name, type(err).__name__)
        ctx.shutdown(reason=reason)

    async def watch_limits() -> None:
        while not ending["reason"]:
            await asyncio.sleep(1.0)
            reason = limits.check()
            if reason:
                await end_session(reason)

    def on_data(packet: rtc.DataPacket) -> None:
        msg = accept_page_packet(packet, user_id, data_rate)
        if msg is None:
            return
        if msg["type"] == "voice_context":
            page.update(msg)   # never logged: it can hold the location
            return
        limits.touch()
        task = spawn(handle_control(msg, user_id, room_name, page.snapshot(), call_control, publish))
        controls.add(task)
        task.add_done_callback(controls.discard)

    async def call_control(payload: Dict) -> Dict:
        return await asyncio.to_thread(brain_client.call_control, payload)

    def on_utterance(uid: str, pcm: bytes, _rate: int, ended: float, continues: bool) -> None:
        # Its own task per utterance: STT overlaps freely and the VAD loop never waits. The slot is
        # reserved now, in speech order, so brain turns run in that order whatever STT does.
        slot = turns.reserve(ended, continues)
        task = asyncio.create_task(transcribe_and_send(uid, pcm, ended, stats, saver, publish, slot, turns))
        stt_tasks.add(task)
        task.add_done_callback(stt_tasks.discard)

    def start_track(track: rtc.Track) -> None:
        if track.kind != rtc.TrackKind.KIND_AUDIO or track.sid in started:
            return
        started.add(track.sid)
        logger.info("listening to a mic track (debug wav %s)", "on" if DEBUG_WAV else "off")
        spawn(run_vad(mic_frames(track), vad, stats, saver, on_utterance, ignore=speaker.guarded,
                      activity=limits.touch))

    def on_participant_left(_p: rtc.RemoteParticipant) -> None:
        if not ctx.room.remote_participants:
            ctx.shutdown(reason="user left")

    async def log_summary() -> None:
        # The user left: queued brain turns are skipped (nothing acts for a user who is gone); a turn
        # already at the brain finishes. Then the call's memory and pending items are cleared, as /ws/voice
        # does when its socket closes. LiveKit allows ~10 s for all of this.
        turns.closed = True
        ending["reason"] = ending["reason"] or "user left"   # stops watch_limits
        await speaker.close()  # nobody is listening any more: stop now, before waiting (open TTS streams cancelled)
        pending = set(stt_tasks) | set(turns.tasks) | set(controls)
        if pending:  # transcriptions still in flight finish, so they count (and their .txt is saved)
            await asyncio.wait(pending, timeout=7)
        await source.aclose()
        if user_id:
            try:
                await asyncio.to_thread(brain_client.end_session, user_id, room_name)
            except Exception as err:
                logger.warning("session %s: memory not cleared (%s); it expires in 30 min", room_name,
                               getattr(err, "code", type(err).__name__))
        logger.info("session %s: %s", room_name, stats.summary())
        logger.info("session %s stt: %s", room_name, stats.stt_summary())
        logger.info("session %s brain: %s", room_name, stats.brain_summary())
        logger.info("session %s chain: %s", room_name, stats.chain_summary())

    ctx.add_shutdown_callback(log_summary)
    spawn(speaker.warm())   # streaming: the Sarvam connection opens while the room connects (nothing billed)
    spawn(warm_backend())   # the backend opens its OpenAI / DB / Redis connections (nothing billed)
    # Register before connecting so a track that arrives during connect isn't missed.
    ctx.room.on("track_subscribed", lambda track, _pub, _p: start_track(track))
    ctx.room.on("participant_disconnected", on_participant_left)
    ctx.room.on("data_received", on_data)
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("joined room %s", room_name)
    options = rtc.TrackPublishOptions()
    options.source = rtc.TrackSource.SOURCE_MICROPHONE
    await ctx.room.local_participant.publish_track(rtc.LocalAudioTrack.create_audio_track(AGENT_TRACK_NAME, source),
                                                   options)
    logger.info("agent audio track published (%d Hz, speak guard %s, tail %.1f s)", source.sample_rate,
                "on" if SPEAK_GUARD else "off", SPEAK_GUARD_TAIL_S)
    limits.touch()   # the idle clock starts once the agent is ready
    spawn(watch_limits())
    logger.info("session limits: idle %.0f s, max %.0f s", IDLE_TIMEOUT_S, MAX_SESSION_S)

    # Tracks that were already subscribed before the handler could see them.
    for participant in ctx.room.remote_participants.values():
        for pub in participant.track_publications.values():
            if pub.track is not None:
                start_track(pub.track)


if __name__ == "__main__":
    cli.run_app(server)
