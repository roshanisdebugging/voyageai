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
import base64
import json
import logging
import os
import sys
import time
import wave
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator, Awaitable, Callable, Dict, List, Optional, Tuple

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import AgentServer, AutoSubscribe, JobContext, JobExecutorType, JobProcess, cli
from livekit.agents.vad import VADEventType
from livekit.plugins import silero

import echo_config

HERE = Path(__file__).parent
# Same keys file as the backend (LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET).
# A variable already set in the shell wins over .env. Loaded before the imports below so echo mode is known before
# deciding what to import (it used to be loaded right after them; the modules below read their settings per call).
load_dotenv(HERE.parent / ".env")

# ---- Echo mode (VOICE_ECHO_MODE=1, echo_config.py) --------------------------------------------------------------
# None = off (today's behaviour). "raw" / "fixed" / "transcript": the voice transport alone, no brain. A bad ECHO_MODE
# raises here, at start.
ECHO_MODE = echo_config.echo_mode()
ECHO_FIXED_TEXT = echo_config.fixed_text()
# Echo mode: the brain (brain_client -> /internal/voice/turn) is never imported. BrainTurns stays in this file but is
# never constructed, so nothing reaches brain_client (if something did, it would fail loudly on None).
if ECHO_MODE is None:
    import brain_client
else:
    brain_client = None  # type: ignore[assignment]
# Raw mode: no STT, no TTS, no Sarvam, no Redis client: those modules are not imported at all, so raw mode needs only
# the three LiveKit variables.
if ECHO_MODE != "raw":
    import acks
    import tts_live
    import stt_compare
    from stt_compare import describe, describe_counts, transcribe_both
else:
    acks = tts_live = stt_compare = None  # type: ignore[assignment]
    describe = describe_counts = transcribe_both = None  # type: ignore[assignment]
# What echo mode turns off whatever its own variable says. Their old values are kept for the startup line.
ECHO_FORCED_OFF: Dict[str, str] = {}
if ECHO_MODE is not None:
    for _name, _off in (("STT_COMPARE", "0"), ("VOICE_DEBUG_STORE", "false"), ("BARGE_IN", "0"), ("ACK_AFTER_S", "0")):
        ECHO_FORCED_OFF[_name] = os.getenv(_name, "")
        os.environ[_name] = _off   # read again below (BARGE_IN, ACK_AFTER_S) and per call (STT_COMPARE)
    if ECHO_MODE == "raw":
        ECHO_FORCED_OFF["SPEAK_GUARD"] = os.getenv("SPEAK_GUARD", "")
        os.environ["SPEAK_GUARD"] = "0"   # the guard would suppress the loopback itself

# ---- Tunable settings -------------------------------------------------------
ACTIVATION_THRESHOLD = 0.6  # silero activation_threshold (deactivation = plugin default, 0.6 - 0.15)
# silero min_silence_duration: silence that ends a turn. A pause this long inside a sentence splits it (measured:
# a gap equal to the setting stays one piece, 0.1 s more splits). VAD_MIN_SILENCE_S=0.9 / 1.1 in backend/.env.
MIN_SILENCE_S = float(os.getenv("VAD_MIN_SILENCE_S", "0.8"))
PREFIX_PADDING_S = 0.5      # silero prefix_padding_duration: audio kept from before speech starts
MAX_SPEECH_S = 29.0         # ours: a longer utterance is closed and a new one starts
                            # (29 + 0.5 s padding stays under Sarvam's 30 s REST limit)
MIN_UTTERANCE_S = 0.5       # ours: filter after "speech ended"; shorter = "dropped (too short)"
# While the brain says a yes / no question is open (VOICE_SAVE_MY_DAY), a short "haan" is sent too; the backend
# takes it only if it is an answer.
MIN_ANSWER_S = 0.25
# min_speech_duration stays at the plugin default (0.05 s) so "speech started" isn't delayed.
# The plugin's own buffer must hold more than one of our pieces; we never use its copy.
MAX_BUFFERED_SPEECH_S = MAX_SPEECH_S + 5
SAMPLE_RATE = 16000         # mic audio is resampled to this (Silero supports 8k/16k)
DEBUG_WAV = os.getenv("VOICE_DEBUG_WAV", "0") == "1"
# The transcript log line shows the words only with VOICE_LOG_TRANSCRIPTS=1 (default off: length, language and
# seconds only). Nothing else in the agent logs words.
LOG_TRANSCRIPTS = os.getenv("VOICE_LOG_TRANSCRIPTS", "0") == "1"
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
                                  # session_end, alive (the heartbeat)
# Every HEARTBEAT_S the agent sends {"type": "alive"} on CONTROL_TOPIC: if they stop (the agent crashed, was stopped
# with Ctrl+C or hangs) the page ends the session ("Voice stopped. Tap to try again.") instead of showing
# "Listening" forever; LiveKit itself can take long, or never, to report a dead agent as gone.
HEARTBEAT_S = 5.0
MAX_DATA_BYTES = 2048             # a bigger page message is dropped
MAX_DATA_PER_S = 10               # page messages beyond this many a second are dropped
# Always-on mic safety: the session ends after this long with no speech (and nothing being answered or spoken),
# and after this long in total. The page has its own, slightly longer, backup timers.
IDLE_TIMEOUT_S = float(os.getenv("VOICE_IDLE_TIMEOUT_S", "120"))
MAX_SESSION_S = float(os.getenv("VOICE_MAX_SESSION_S", "600"))
END_SESSION_CODES = ("rate_limited", "demo_limit")  # brain errors after which every further sentence fails too
# Step 9, failures (Health): the first speech-to-text failure in a row plays the pre-made "stt_failed" line;
# STT_DOWN_AFTER in a row end the session ("stt_down"). A brain failure plays the "backend_failed" line; the backend
# unreachable (or timing out / a 5xx) BACKEND_DOWN_AFTER times in a row ends it ("backend_down"); the LLM failing
# (the brain answers with one of LLM_DOWN_CODES) as many times in a row ends it too ("llm_down"). The page shows why.
STT_DOWN_AFTER = 3
BACKEND_DOWN_AFTER = 2
LLM_DOWN_CODES = ("llm_error", "llm_transient_twice", "rate_limited")   # voice/agent.py's LLM failures (in reply)
# The user's connection dropped (not a "leave"): wait this long for them to reconnect before ending the session.
RECONNECT_GRACE_S = float(os.getenv("VOICE_RECONNECT_GRACE_S", "20"))


def _per_min(raw: Optional[str], default: int = 20) -> int:
    """VOICE_STT_PER_MIN: a whole number >= 1; anything else (empty, 0, negative, text) = the default. No "off"."""
    try:
        value = int(str(raw).strip())
    except (TypeError, ValueError):
        return default
    return value if value >= 1 else default


# Step 9 cheap protection: speech-to-text calls one session may make in any 60 s (utterances AND barge-in checks).
# Reaching it ends the session with "stt_limit" (and the pre-made stt_limit line). Inside the agent only.
STT_PER_MIN = _per_min(os.getenv("VOICE_STT_PER_MIN"))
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
# Step 7, barge-in (BARGE_IN=1; default 0 = the speak guard above, unchanged). Speech that starts while the agent is
# speaking (or in the guard tail) is a candidate: after BARGE_IN_PAUSE_S of speech the reply pauses; it stops for good
# (Speaker.interrupt) only when the speech reaches BARGE_IN_COMMIT_S AND its level is at least BARGE_IN_MIN_DBFS
# (RMS of the speech so far, dBFS; logged on every decision so the bar can be tuned per mic) AND a Sarvam check of
# the audio so far hears at least BARGE_IN_MIN_WORDS words. Else it resumes BARGE_IN_RESUME_S after the pause, from
# the exact played position, and the candidate's speech is ignored (as the guard does). The extra Sarvam checks are
# capped at BARGE_IN_CHECKS_PER_MIN per session (over the cap: no check, so no commit); at most
# BARGE_IN_MAX_CHECKS per candidate (a re-check after BARGE_IN_RECHECK_S more speech).
BARGE_IN = os.getenv("BARGE_IN", "0") == "1"
BARGE_IN_PAUSE_S = float(os.getenv("BARGE_IN_PAUSE_S", "0.3"))
BARGE_IN_COMMIT_S = float(os.getenv("BARGE_IN_COMMIT_S", "0.6"))
BARGE_IN_MIN_DBFS = float(os.getenv("BARGE_IN_MIN_DBFS", "-30"))
BARGE_IN_MIN_WORDS = int(os.getenv("BARGE_IN_MIN_WORDS", "2"))
BARGE_IN_RESUME_S = float(os.getenv("BARGE_IN_RESUME_S", "1.5"))
BARGE_IN_CHECKS_PER_MIN = int(os.getenv("BARGE_IN_CHECKS_PER_MIN", "10"))
BARGE_IN_MAX_CHECKS = 2
BARGE_IN_RECHECK_S = 0.5
BARGE_IN_END_WAIT_S = 2.0    # speech ended with a check still running: wait this long for it
# Never resume while a Sarvam check is still running: wait for it, at most this long, then resume.
BARGE_IN_CHECK_WAIT_S = float(os.getenv("BARGE_IN_CHECK_WAIT_S", "2.0"))
# "Not Cruiser's own words": when at least this share of a check's words are words of the reply being played (or
# paused), it is the agent hearing itself: no commit; it resumes as for a false trigger. Further checks then use
# only the last BARGE_IN_ECHO_WINDOW_S of speech, BARGE_IN_ECHO_RECHECK_S apart, at most BARGE_IN_ECHO_MAX_CHECKS in
# all (the user may start speaking over the echo). Words are compared in memory only, never logged.
# OFF by default: on real Sarvam output it did not stop speaker echo (the first second of echo is mis-heard as other
# words). "off", "0", "" or anything that is not a share in (0, 1] means off, never "match everything".
def parse_echo_match(raw: Optional[str]) -> Optional[float]:
    """BARGE_IN_ECHO_MATCH -> the share (0 < x <= 1) or None (the check is off)."""
    s = (raw or "").strip().lower()
    if s in ("", "off", "0", "none", "false", "no"):
        return None
    try:
        x = float(s)
    except ValueError:
        logging.getLogger("cruiser-agent").warning("BARGE_IN_ECHO_MATCH is not a number: own-echo check off")
        return None
    if not 0 < x <= 1:
        logging.getLogger("cruiser-agent").warning("BARGE_IN_ECHO_MATCH outside (0, 1]: own-echo check off")
        return None
    return x


BARGE_IN_ECHO_MATCH = parse_echo_match(os.getenv("BARGE_IN_ECHO_MATCH", "off"))
BARGE_IN_ECHO_WINDOW_S = 1.5
BARGE_IN_ECHO_RECHECK_S = 1.0
BARGE_IN_ECHO_MAX_CHECKS = 4
# Echo mode, raw: the mic is read at 48000 Hz, the rate WebRTC decodes Opus at (no resampling), and the agent's track
# is created at the same rate, so the loopback is never pitch / speed shifted. A first frame at another rate is an
# error (logged and the loopback stops), never resampled quietly.
RAW_SAMPLE_RATE = 48000
RAW_ACTIVITY_DBFS = -45.0   # raw mode has no VAD: a mic frame louder than this counts as speech for the idle timer
ECHO_CONTROL_TYPES = ("echo_speak_test",)   # page -> agent on voice_control, echo mode only
# -----------------------------------------------------------------------------

logger = logging.getLogger("cruiser-agent")


def worker_pool_settings() -> Tuple[int, JobExecutorType]:
    """How many job runners to keep warm (each has run prewarm, so the Silero model is already loaded when a session
    arrives) and whether a job runs in its own process or as a thread of the worker.
    The SDK's defaults were the stall: `dev` keeps 0 warm runners (prewarm ran only when a session arrived, ~3.7 s on
    this laptop), `start` keeps one per CPU (16 here: 16 Silero loads in one process, 640 ms event-loop blocks at
    start), and on Windows every job is a thread of the worker, so a session's work competes with the worker's own
    LiveKit pings for one GIL. A bad value raises here, at start."""
    raw_n = os.getenv("LIVEKIT_IDLE_RUNNERS", "1").strip()
    if not raw_n.isdigit():
        raise ValueError(f"LIVEKIT_IDLE_RUNNERS must be a whole number >= 0, got {raw_n!r}")
    raw_x = os.getenv("LIVEKIT_JOB_EXECUTOR", "process").strip().lower()
    if raw_x not in ("process", "thread"):
        raise ValueError(f"LIVEKIT_JOB_EXECUTOR must be process or thread, got {raw_x!r}")
    return int(raw_n), JobExecutorType(raw_x)


IDLE_RUNNERS, JOB_EXECUTOR = worker_pool_settings()
# A process runner on this laptop took 6.96 s to start (spawn + importing this file; prewarm itself 0.24 s) against
# the SDK's 10 s default, after which it kills the runner and starts another. 30 s keeps a slow start a slow start.
INIT_RUNNER_TIMEOUT_S = 30.0
server = AgentServer(num_idle_processes=IDLE_RUNNERS, job_executor_type=JOB_EXECUTOR,
                     initialize_process_timeout=INIT_RUNNER_TIMEOUT_S)


def load_vad() -> silero.VAD:
    return silero.VAD.load(
        activation_threshold=ACTIVATION_THRESHOLD,
        min_silence_duration=MIN_SILENCE_S,
        prefix_padding_duration=PREFIX_PADDING_S,
        max_buffered_speech=MAX_BUFFERED_SPEECH_S,
        sample_rate=SAMPLE_RATE,
    )


def debug_store_on() -> bool:
    """The backend's voice debug store rule (voice/debug_store.enabled): VOICE_DEBUG_STORE=true and a database URL.
    Echo mode sets VOICE_DEBUG_STORE=false in this process (and never calls the backend, which owns the store)."""
    return ((os.getenv("VOICE_DEBUG_STORE") or "").strip().lower() == "true"
            and bool((os.getenv("VOICE_DEBUG_DATABASE_URL") or "").strip()))


def debug_flag_on() -> bool:
    """VOICE_DEBUG_STORE=true alone: the backend's logs/voice_errors.md is on (with a database URL, the recordings and
    rows too: debug_store_on). Only then does the agent send recordings / failures to the backend."""
    return (os.getenv("VOICE_DEBUG_STORE") or "").strip().lower() == "true"


def privacy_line() -> str:
    """Every setting that keeps or shows the user's words or audio, with its real value now."""
    def onoff(flag: bool) -> str:
        return "on" if flag else "off"
    return (f"privacy: debug wav {onoff(DEBUG_WAV)}, stt compare {onoff(os.getenv('STT_COMPARE', '0') == '1')}, "
            f"barge-in {onoff(BARGE_IN)}, transcripts in log {onoff(LOG_TRANSCRIPTS)}, "
            f"debug store {onoff(debug_store_on())}")


def prewarm(proc: JobProcess) -> None:
    # Runs once per job runner (LIVEKIT_IDLE_RUNNERS are kept warm), before any session: load the model a single
    # time. Raw echo mode has no VAD.
    t0 = time.perf_counter()
    if ECHO_MODE != "raw":
        proc.userdata["vad"] = load_vad()
    logger.info("prewarm done in %.2f s (pid %d, %s runner)", time.perf_counter() - t0, os.getpid(),
                JOB_EXECUTOR.value)


server.setup_fnc = prewarm


class SttBudget:
    """At most per_min speech-to-text calls in any 60 s for one session (utterances and barge-in checks together).
    take() records a call and returns True, or returns False (nothing recorded) once the cap is reached; the first
    refusal calls on_exceeded once (the session ends)."""

    def __init__(self, per_min: int = STT_PER_MIN, on_exceeded: Optional[Callable[[], None]] = None,
                 now: Callable[[], float] = time.monotonic):
        self.per_min, self.on_exceeded, self.now = per_min, on_exceeded, now
        self.times: deque = deque()
        self.refused = 0
        self.calls = {"utterance": 0, "barge": 0}

    def used(self) -> int:
        cut = self.now() - 60.0
        while self.times and self.times[0] <= cut:
            self.times.popleft()
        return len(self.times)

    def take(self, kind: str = "utterance") -> bool:
        if self.used() >= self.per_min:
            self.refused += 1
            if self.refused == 1:
                logger.info("stt cap reached: %d calls in the last minute (VOICE_STT_PER_MIN %d)", self.per_min,
                            self.per_min)
                if self.on_exceeded:
                    self.on_exceeded()
            return False
        self.times.append(self.now())
        self.calls[kind] = self.calls.get(kind, 0) + 1
        return True


class TurnLog:
    """Step 9: one `voice_turn {json}` log line per turn: timings, counts and codes, NEVER words. Pieces of a split
    utterance are joined into the turn of the last piece. A turn's line is written when it ends: spoken (or cut /
    dropped), no speech, skipped or failed; flush() writes what is still open when the session ends."""

    def __init__(self, emit: Optional[Callable[[str], None]] = None):
        self.emit = emit or (lambda line: logger.info("voice_turn %s", line))
        self.open: Dict[str, Dict] = {}
        self.finished: deque = deque(maxlen=50)   # ids already written: late additions are ignored
        self.count = 0

    def add(self, rid: str, **fields) -> None:
        if rid in self.finished:
            return
        entry = self.open.setdefault(rid, {"id": rid})
        for key, value in fields.items():
            if key in ("stt_ms", "audio_ms", "pieces") and key in entry:
                entry[key] += value
            else:
                entry[key] = value

    def merge(self, ids: List[str]) -> None:
        """A split utterance's pieces -> the last piece's turn (summed STT / audio)."""
        rid = ids[-1]
        for other in ids[:-1]:
            fields = self.open.pop(other, None) or {}
            fields.pop("id", None)
            self.add(rid, **fields)

    def done(self, rid: str, **fields) -> None:
        if rid in self.finished:
            return
        self.add(rid, **fields)
        entry = self.open.pop(rid)
        self.finished.append(rid)
        self.count += 1
        self.emit(json.dumps(entry, separators=(",", ":"), sort_keys=True))

    def item_done(self, rid: str, info: Dict) -> None:
        """Speaker.on_item_done: an ack / line adds to its turn; a reply's audio ends it."""
        if "ack" in info or "line" in info:
            self.add(rid, **info)
            return
        outcome = ("interrupted" if info.get("interrupted") else
                   "tts_failed" if info.get("tts_error") and not info.get("tts_audio_s") else "spoken")
        self.done(rid, outcome=outcome, **info)

    def flush(self, outcome: str = "session_ended") -> None:
        for rid in list(self.open):
            self.done(rid, outcome=self.open[rid].get("outcome", outcome))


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
    lines_played: int = 0   # step 9: pre-made failure lines played
    # step 9 structured logs (voice_session): counts only
    stt_calls: int = 0      # utterance STT calls (barge-in checks: BargeIn.counts)
    stt_audio_s: float = 0.0
    tts_calls: int = 0
    tts_chars: int = 0
    tts_audio_s: float = 0.0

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
                  activity: Optional[Callable[[], None]] = None,
                  barge: Optional["BargeIn"] = None,
                  gate: Optional["BrainTurns"] = None,
                  on_vad: Optional[Callable[[str], None]] = None) -> None:
    """Push mic frames through one VAD stream and act on its events.
    ignore(): True while the agent is speaking (Speaker.guarded); speech that starts then is ignored entirely.
    activity(): called when the user's (not ignored) speech starts and ends (the idle timer).
    barge (BARGE_IN=1, used instead of ignore): speech that starts while the agent speaks is a candidate; barge
    decides (pause / commit / resume) as it goes, and at its end whether it is kept (committed) or ignored.
    on_vad(state) (echo mode's page readout; None = nothing): "speech_started", "speech_ended", "dropped", "ignored"."""
    stream = vad.stream()

    def vad_state(state: str) -> None:
        if on_vad is not None:
            on_vad(state)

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
    candidate = False  # barge-in: inside an utterance that started while the agent was speaking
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
                vad_state("ignored")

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
                candidate = barge is not None and barge.start(ev.timestamp)
                logger.info("t=%.2fs speech started%s", ev.timestamp, " (agent speaking: barge-in candidate)"
                            if candidate else "")
                vad_state("speech_started")

            elif ev.type == VADEventType.INFERENCE_DONE and ev.speaking and in_speech:
                buf.extend(f.data.tobytes() for f in ev.frames)
                if candidate:
                    # speech_duration keeps growing through a trailing silence (until min_silence ends the turn);
                    # the rules use the speech itself.
                    silence = getattr(ev, "raw_accumulated_silence", 0.0) or 0.0
                    barge.progress(max(0.0, ev.speech_duration - silence), buf, rate, silence)
                    if not barge.committed():
                        continue   # an undecided candidate is never split into pieces
                if ev.speech_duration - offset >= MAX_SPEECH_S:
                    await close_piece(ev.speech_duration - offset, ev.timestamp, " (max length)", continues=True)
                    offset, buf = ev.speech_duration, []
                    logger.info("t=%.2fs speech started (continues)", ev.timestamp)

            elif ev.type == VADEventType.END_OF_SPEECH and in_speech:
                in_speech = stats.speaking = False
                if activity:
                    activity()
                if candidate:
                    candidate = False
                    if not await barge.end(ev.speech_duration, buf, rate, ev.silence_duration):
                        stats.ignored += 1
                        logger.info("t=%.2fs ignored speech ended (%.2f s, barge-in not committed)", ev.timestamp,
                                    ev.speech_duration)
                        buf = []
                        continue
                # Filter on the whole spoken stretch, so the tail of a split utterance is kept.
                short = ev.speech_duration < MIN_UTTERANCE_S
                if ev.speech_duration < (gate.min_utterance() if gate else MIN_UTTERANCE_S):
                    stats.dropped += 1
                    logger.info("t=%.2fs dropped (too short, %.2f s)", ev.timestamp, ev.speech_duration)
                    vad_state("dropped")
                else:
                    if short and gate:
                        gate.mark_short()       # read by reserve() inside on_utterance
                    vad_state("speech_ended")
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
            if _number(loc.get("at")) is not None:      # when the device read it (the backend checks the age)
                location["at"] = _number(loc["at"])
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
    if kind in ECHO_CONTROL_TYPES and ECHO_MODE is not None:   # the test page's "Speak test line"
        return {"type": kind}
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
    short: bool = False             # under MIN_UTTERANCE_S, kept only because a yes / no question was open


def backend_down_code(code: str) -> bool:
    """A brain error that means the backend itself is unreachable / not answering (not a refusal)."""
    code = code or ""
    return (code.startswith("backend_unreachable") or code == "timeout"
            or (code.startswith("http_5") and len(code) == 8))


def _stt_pin(slot) -> Optional[str]:
    """Sarvam's language code when the user chose a language that has one (a pack language), else None (as before)."""
    try:
        from voice.languages import sarvam_stt_code
        return sarvam_stt_code(((slot.context if slot else None) or {}).get("voice_language"))
    except Exception:
        return None


def spoken_language(chosen: Optional[str], stt_language: Optional[str], last: str = "hi") -> str:
    """hi / en / bn for a pre-made line: the voice language chosen on the page, else the STT language, else `last`.
    A chosen language added by a pack is its own code (its lines are in acks.py)."""
    chosen = str(chosen or "").lower()
    if chosen in ("hi", "en", "bn"):
        return chosen
    if chosen:
        from voice.languages import LANGUAGES      # a language added by a pack is its own code
        if chosen in LANGUAGES and LANGUAGES[chosen].pack:
            return chosen
    code = (stt_language or "").lower()
    if code:
        return "en" if code.startswith("en") else "bn" if code.startswith("bn") else "hi"
    return last if last in ("hi", "en", "bn") else "hi"


class Health:
    """Step 9: what the session does when a stage fails (counts in a row; any success resets that stage's count).

    STT: the first failure in a row plays the "stt_failed" line; STT_DOWN_AFTER in a row end the session (stt_down).
    Brain unreachable (backend_down_code): the "backend_failed" line; BACKEND_DOWN_AFTER in a row end it (backend_down).
    LLM (the brain answered with reply.error_code in LLM_DOWN_CODES): the same line INSTEAD of speaking the brain's
    error text; LLM_DOWN_AFTER (= BACKEND_DOWN_AFTER) in a row end it (llm_down). Other brain errors: the line, no end.
    END_SESSION_CODES (rate_limited, demo_limit) are left to on_brain_error (it ends the session at once).
    `line(rid, name, lang)` -> True if a pre-made file was queued; `end(reason)` ends the session (once)."""

    def __init__(self, line: Callable[[str, str, str], bool], end: Callable[[str], None],
                 context: Optional[Callable[[], Dict]] = None,
                 stt_down_after: int = STT_DOWN_AFTER, backend_down_after: int = BACKEND_DOWN_AFTER):
        self.line, self.end, self.context = line, end, context
        self.stt_down_after, self.backend_down_after = stt_down_after, backend_down_after
        self.stt_streak = self.backend_streak = self.llm_streak = 0
        self.stt_failures = self.backend_failures = self.llm_failures = 0
        self.ended: Optional[str] = None
        self.last_language = "hi"

    def language(self, stt_language: Optional[str] = None) -> str:
        chosen = (self.context() or {}).get("voice_language") if self.context else None
        lang = spoken_language(chosen, stt_language, self.last_language)
        self.last_language = lang
        return lang

    def _end(self, reason: str) -> str:
        if not self.ended:
            self.ended = reason
            logger.info("session ending: %s", reason)
            self.end(reason)
        return "end"

    def stt(self, rid: str, ok: bool, language: Optional[str] = None) -> Optional[str]:
        """After each STT call of an utterance: None, "line" or "end"."""
        if ok:
            self.stt_streak = 0
            if language:
                self.language(language)
            return None
        self.stt_streak += 1
        self.stt_failures += 1
        if self.stt_streak >= self.stt_down_after:
            return self._end("stt_down")
        if self.stt_streak == 1 and not self.ended:
            self.line(rid, "stt_failed", self.language())
            return "line"
        return None

    def brain_error(self, rid: str, code: str, language: Optional[str] = None) -> Optional[str]:
        """The brain call raised (BrainTurns' error branch)."""
        if code in END_SESSION_CODES or self.ended:
            return None
        self.backend_failures += 1
        if backend_down_code(code):
            self.backend_streak += 1
            if self.backend_streak >= self.backend_down_after:
                return self._end("backend_down")
        self.line(rid, "backend_failed", self.language(language))
        return "line"

    def brain_reply(self, rid: str, error_code: Optional[str], language: Optional[str] = None) -> bool:
        """The brain answered. True = handled here (a line was queued or the session ends): don't speak the reply."""
        self.backend_streak = 0
        if error_code not in LLM_DOWN_CODES:
            self.llm_streak = 0
            return False
        self.llm_failures += 1
        self.llm_streak += 1
        if self.llm_streak >= self.backend_down_after:
            self._end("llm_down")
            return True
        if self.ended:
            return True
        return self.line(rid, "backend_failed", self.language(language))   # no file: the reply is spoken (TTS)

    def counts(self) -> Dict[str, int]:
        return {"stt_failures": self.stt_failures, "backend_failures": self.backend_failures,
                "llm_failures": self.llm_failures}


LEFT_FOR_GOOD = {int(getattr(rtc.DisconnectReason, name)) for name in
                 ("CLIENT_INITIATED", "PARTICIPANT_REMOVED", "ROOM_DELETED", "ROOM_CLOSED")
                 if hasattr(rtc.DisconnectReason, name)}


class LeaveGrace:
    """Step 9: the user's participant went away. They left on purpose (hung up, removed, room gone): end at once.
    Anything else (network drop, signal lost, a reconnect that replaces the old participant): wait grace_s for them
    to come back (participant_connected cancels) before ending, so a LiveKit reconnect never ends the session."""

    def __init__(self, remaining: Callable[[], int], shutdown: Callable[[str], None],
                 grace_s: float = RECONNECT_GRACE_S):
        self.remaining, self.shutdown, self.grace_s = remaining, shutdown, grace_s
        self._wait: Optional[asyncio.Task] = None
        self.waits = 0   # how many times a drop was waited out (the summary)

    def left(self, reason) -> None:
        if self.remaining():
            return   # someone is still here (e.g. the reconnected participant joined first)
        try:
            code = int(reason)
        except (TypeError, ValueError):
            code = -1
        if code in LEFT_FOR_GOOD or self.grace_s <= 0:
            self.cancel()
            self.shutdown("user left")
            return
        if self._wait is None or self._wait.done():
            self.waits += 1
            logger.info("user's connection dropped (reason %s): waiting %.0f s for a reconnect", code, self.grace_s)
            self._wait = asyncio.create_task(self._later())

    def joined(self) -> None:
        if self._wait is not None and not self._wait.done():
            logger.info("user reconnected: the session goes on")
        self.cancel()

    def cancel(self) -> None:
        if self._wait is not None and not self._wait.done():
            self._wait.cancel()
        self._wait = None

    async def _later(self) -> None:
        await asyncio.sleep(self.grace_s)
        if not self.remaining():
            self.shutdown("user left (no reconnect)")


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
                 ack: Optional[Callable[[str, str, float], bool]] = None, ack_after_s: float = ACK_AFTER_S,
                 health: Optional["Health"] = None, turnlog: Optional["TurnLog"] = None):
        self.call_brain, self.publish, self.stats = call_brain, publish, stats
        self.turnlog = turnlog          # step 9: the voice_turn log lines
        self.health = health            # step 9: failure lines / ending the session when a stage is down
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
        self.expects_yes_no = False     # from the brain's last reply
        self.session_language: Optional[str] = None   # the brain's language lock, for short utterances' acks
        self._short_next = False
        self.debug_pieces: Dict[str, Dict] = {}   # VOICE_DEBUG_STORE only: utterance id -> {"pcm", "stt_ms"}

    def debug_report(self, uid: str, stage: str, detail: str, pcm: bytes = b"", ended: Optional[float] = None) -> None:
        """VOICE_DEBUG_STORE only: a failure the backend can't see (stage "stt" / "tts"). Never blocks or raises."""
        if not (debug_flag_on() and self.user_id):
            return
        payload = {"user_id": self.user_id, "conversation_id": self.conversation_id, "utterance_id": uid, "stage": stage,
                   "detail": str(detail)[:200], "audio_ms": len(pcm) * 1000 // (2 * SAMPLE_RATE),
                   "total_ms": int((time.perf_counter() - ended) * 1000) if ended is not None else 0,
                   **({"stt_model": stt_compare.SARVAM_MODEL} if stage == "stt" else {}),
                   **({"audio_b64": base64.b64encode(pcm).decode()} if pcm and debug_store_on() else {})}

        async def send() -> None:
            try:
                await asyncio.to_thread(brain_client.debug_failure, payload)
            except Exception as err:
                logger.warning("%s %s failure not saved to the debug store (%s)", uid, stage,
                               getattr(err, "code", type(err).__name__))
        self._spawn(send())

    def _debug_fields(self, ids: List[str], ended: float) -> Dict:
        """VOICE_DEBUG_STORE only: this turn's recording and timings for the backend's debug store; else {}."""
        pieces = [p for p in (self.debug_pieces.pop(uid, None) for uid in ids) if p]
        if not pieces:
            return {}
        return {"debug_audio_b64": base64.b64encode(b"".join(p["pcm"] for p in pieces)).decode(),
                "debug_stt_ms": sum(p["stt_ms"] for p in pieces), "debug_stt_model": stt_compare.SARVAM_MODEL,
                "debug_before_ms": max(0, int((time.perf_counter() - ended) * 1000))}

    def min_utterance(self) -> float:
        return MIN_ANSWER_S if self.expects_yes_no else MIN_UTTERANCE_S

    def mark_short(self) -> None:
        self._short_next = True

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
        short, self._short_next = self._short_next, False
        return Slot(prev, done, inbound, outbound, context, short)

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
            await self._turn(slot.prev, text, ids, language, audio_ms, ended, slot.context, own=slot.done,
                             short=slot.short and not slot.inbound)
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
        return spoken_language((context or {}).get("voice_language"), language)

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
                    own: Optional[asyncio.Future] = None, short: bool = False) -> None:
        rid = ids[-1]  # the row of the last piece on the page
        log = self.turnlog
        if log:
            log.merge(ids)
        waited_from = time.perf_counter()
        if prev:
            await prev  # one brain call at a time, in speech order
        waited = time.perf_counter() - waited_from
        debug = self._debug_fields(ids, ended)
        if self.closed or not text.strip() or not self.user_id:
            self.stats.brain_skipped += 1
            why = "call ended" if self.closed else ("no user in dispatch metadata" if text.strip() else "empty transcript")
            logger.info("%s brain skipped (%s)", rid, why)
            if log:
                log.done(rid, outcome="skipped", reason="call_ended" if self.closed else
                         ("no_user" if text.strip() else "empty_transcript"))
            if not self.closed:
                await self._send({"type": "turn_skipped", "id": rid}, rid)   # the page stops showing "thinking"
            return
        payload = {"user_id": self.user_id, "conversation_id": self.conversation_id, "utterance_id": "+".join(ids),
                   "text": text, "language": language, "trip_id": self.trip_id, "audio_ms": audio_ms}
        if context is not None:   # the page's hints; the backend checks each (trip ownership, location, place)
            payload.update({"trip_id": context.get("trip_id"), "screen": context.get("screen"),
                            "location": context.get("location"), "screen_place": context.get("screen_place"),
                            "voice_language": context.get("voice_language")})
        if short:
            payload["short_answer"] = True
        payload.update(debug)
        started = time.perf_counter()
        ack_language = self._ack_language(
            self.session_language if self.session_language and (len(text.split()) <= 3 or audio_ms < 1500) else language,
            context)
        ack_timer = (asyncio.create_task(self._ack_later(rid, ack_language, ended, own))
                     if self.ack and self.ack_after_s > 0 and not short else None)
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
            if log:
                log.done(rid, outcome="brain_error", error=code, brain_ms=int((time.perf_counter() - started) * 1000),
                         waited_ms=int(waited * 1000))
            message = getattr(err, "message", None)
            await self._send({"type": "error", "id": rid, "stage": "brain", "code": code,
                              **({"message": message} if message else {})}, rid)
            if self.on_error:
                self.on_error(code)
            if self.health:
                self.health.brain_error(rid, code, language)
            return
        brain_s = time.perf_counter() - started
        if ack_timer:
            ack_timer.cancel()   # answered in time: no ack (an ack already queued plays; the reply follows it)
        if body.get("ignored"):  # a short sound that was no answer: as if it had been dropped
            self.stats.brain_skipped += 1
            if log:
                log.done(rid, outcome="skipped", reason="short_not_answer")
            await self._send({"type": "turn_skipped", "id": rid}, rid)
            return
        self.expects_yes_no = bool(body.get("expects_yes_no"))
        self.session_language = body.get("session_language")
        message = {"type": "reply_meta", "id": rid, **({"ids": ids} if len(ids) > 1 else {}), **body["reply"]}
        if log:
            log.add(rid, brain_ms=int(brain_s * 1000), backend_ms=body.get("brain_ms"), pre_ms=body.get("pre_ms"),
                    waited_ms=int(waited * 1000), action=str(body["reply"].get("action") or "")[:40] or None,
                    error_code=body["reply"].get("error_code"))
        sent = await self._send(message, rid)
        if not sent and log:
            log.done(rid, outcome="not_sent")
        if sent:
            after = time.perf_counter() - ended
            self.stats.brain_s.append(brain_s)
            self.stats.reply_after_s.append(after)
            backend_s, pre_s = body.get("brain_ms", 0) / 1000, body.get("pre_ms", 0) / 1000
            logger.info("%s brain %.2f s (backend %.2f s + checks %.2f s, hop %.2f s, waited %.2f s) | "
                        "speech ended -> reply sent %.2f s | %s", rid, brain_s, backend_s, pre_s,
                        max(0.0, brain_s - backend_s - pre_s), waited, after, body["reply"].get("action"))
            reply_text = body["reply"].get("reply_text") or ""
            if log:
                log.add(rid, reply_after_ms=int(after * 1000))
            if self.health and self.health.brain_reply(rid, body["reply"].get("error_code"), language):
                if log:
                    log.done(rid, outcome="line_instead")
                return   # a pre-made line instead of the brain's error text (or the session is ending)
            if self.speak and reply_text.strip():
                self.speak(rid, reply_text, body.get("tts_language"), ended)  # the text is already on the page
            elif log:
                log.done(rid, outcome="no_speech")


@dataclass
class _Ack:
    """A cached acknowledgement in the Speaker's queue: ready PCM, no TTS call."""
    pcm: bytes
    rate: int
    text: Optional[str] = None   # what it says (barge-in's own-words check)
    line: bool = False           # step 9: a pre-made failure line (plays in full, never faded for a reply)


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
                 synth: Optional[Callable[[str, Optional[str]], "tts_live.Speech"]] = None,
                 guard: bool = SPEAK_GUARD, tail_s: float = SPEAK_GUARD_TAIL_S,
                 streaming: Optional[bool] = None, open_stream: Optional[Callable] = None,
                 on_interrupted: Optional[Callable[[str, int, Optional[int], Optional[int]], None]] = None,
                 on_item_done: Optional[Callable[[str, Dict], None]] = None):
        # synth default: tts_live.synthesize, looked up here (raw echo mode never imports tts_live nor makes a Speaker)
        self.source, self.publish, self.stats = source, publish, stats
        self.synth = synth or tts_live.synthesize
        # Step 9: (rid, {tts counts / timings / codes}) when a queued item ends (played, cut, dropped, failed).
        self.on_item_done = on_item_done
        # Step 7 stage 3: (rid, played_ms, total_ms or None, received_ms or None) for each reply cut or dropped by
        # interrupt(); the agent tells the backend, which shortens that reply in the conversation memory.
        self.on_interrupted = on_interrupted
        self._texts: Dict[int, str] = {}   # id(queue item) -> the reply text (own-words check; memory only)
        self._last_text: Optional[str] = None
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
        self._now: Optional[Dict] = None               # its rid, kind, PCM, cursor, sample rate, end sent
        self.paused = False                            # barge-in: playback held (pause() / resume())
        self._resumed = asyncio.Event()                # set = not paused
        self._resumed.set()
        self.pauses = 0                                # pause() calls that held something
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
        self.stats.tts_calls += 1
        self.stats.tts_chars += len(text)
        if self.streaming:
            stream = self.open_stream(text, language, self._http_session())
            self.pending += 1
            self._waiting.append(stream)
            self._reply_ready = lambda: (getattr(stream, "first_ms", None) is not None
                                         or getattr(stream, "total_ms", None) is not None)
            self._texts[id(stream)] = text
            self._queue.put_nowait((rid, ended, stream))
            self._start_streams()
            return
        tts = asyncio.ensure_future(asyncio.to_thread(self.synth, text, language))
        self.pending += 1
        self._reply_ready = tts.done
        self._texts[id(tts)] = text
        self._queue.put_nowait((rid, ended, tts))

    def ack(self, rid: str, pcm: bytes, rate: int, ended: float, text: Optional[str] = None) -> bool:
        """Queues a cached acknowledgement (bytes, no TTS) if nothing is playing or queued. The reply queued after it
        plays only once it ends (never mixed); see _play_ack for how short that wait is kept."""
        if self.closed or not pcm or self.busy():
            return False
        self._reply_ready = None
        self.pending += 1
        self._queue.put_nowait((rid, ended, _Ack(pcm, rate, text)))
        return True

    def line(self, rid: str, pcm: bytes, rate: int, text: Optional[str] = None) -> bool:
        """Step 9: queues a pre-made failure line (bytes, no TTS: TTS may be what is down). Unlike an ack it is queued
        even behind a reply and plays in full."""
        if self.closed or not pcm:
            return False
        self.pending += 1
        self._queue.put_nowait((rid, time.perf_counter(), _Ack(pcm, rate, text, line=True)))
        return True

    def current_text(self) -> Optional[str]:
        """The text of what is playing (or paused) now; in the guard tail, of what just played. Memory only."""
        if self._now is not None:
            return self._now.get("text")
        return self._last_text if time.perf_counter() < self.guard_until else None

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
            text = tts.text if isinstance(tts, _Ack) else self._texts.pop(id(tts), None)
            self._now = {"rid": rid, "item": tts, "ack": isinstance(tts, _Ack), "pcm": bytearray(), "cursor": 0,
                         "frame": 0, "rate": 0, "end_sent": False, "text": text}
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
                self._last_text = text
                self._item_done(rid, tts, text, sub)
                self._current, self._now = None, None
                self.pending -= 1
                self._queue.task_done()

    def _item_done(self, rid: str, item, text: Optional[str], sub: Optional[asyncio.Task]) -> None:
        """Step 9: the counts of one finished item for the turn log (an ack / line: its kind only). Never raises."""
        try:
            if isinstance(item, _Ack):
                info: Dict = {"line" if item.line else "ack": 1}
            else:
                info = {"tts_chars": len(text or "")}
                audio_s, first_ms, total_ms, error = 0.0, None, None, None
                if hasattr(item, "audio_bytes"):   # a stream
                    rate = getattr(item, "sample_rate", 0) or 0
                    audio_s = item.audio_bytes / 2 / rate if rate else 0.0
                    first_ms, total_ms, error = item.first_ms, item.total_ms, item.error
                elif isinstance(item, asyncio.Future) and item.done() and not item.cancelled()                         and item.exception() is None:   # REST: the whole call
                    speech = item.result()
                    rate = getattr(speech, "sample_rate", 0) or 0
                    audio_s = len(speech.pcm or b"") / 2 / rate if rate else 0.0
                    first_ms = total_ms = speech.tts_ms
                    error = speech.error
                self.stats.tts_audio_s += audio_s
                now = self._now or {}
                first_frame = now.get("first_frame_s")   # "speech ended" -> first frame pushed to the track
                info.update(tts_audio_s=round(audio_s, 2), tts_first_ms=first_ms, tts_total_ms=total_ms,
                            tts_error=error, interrupted=bool(sub is not None and sub.cancelled()) or None,
                            first_frame_ms=int(first_frame * 1000) if first_frame is not None else None,
                            gaps=now.get("gaps"))
            if self.on_item_done is not None:
                self.on_item_done(rid, {k: v for k, v in info.items() if v is not None})
        except Exception as err:
            logger.warning("%s turn log failed (%s)", rid, type(err).__name__)

    async def _push(self, frame) -> None:
        """Every frame of the item playing goes through here: kept in its PCM (so a resume can push again from the
        exact played position), then pushed by _flush (which holds while paused)."""
        now = self._now
        if now is None:   # not an item of the queue (never happens in the agent); push as is
            await self.source.capture_frame(frame)
            return
        now["pcm"] += bytes(frame.data)
        now["rate"], now["frame"] = frame.sample_rate, frame.samples_per_channel
        await self._flush()

    async def _flush(self) -> None:
        """Pushes the item's PCM from the cursor to its end, frame by frame; waits while paused. The cursor moves
        before each capture (as the source's own queued_duration does), so played = cursor - queued."""
        now = self._now
        while True:
            await self._resumed.wait()
            if now is None or self.closed:
                return
            n = now["frame"]
            start = now["cursor"] * 2
            if start >= len(now["pcm"]) or not n:
                return
            chunk = bytes(now["pcm"][start:start + n * 2])
            if len(chunk) < n * 2:
                chunk += b"\0" * (n * 2 - len(chunk))
            now["cursor"] += n
            pauses = self.pauses
            await self.source.capture_frame(rtc.AudioFrame(chunk, now["rate"], 1, n))
            if self.pauses != pauses and self.paused:
                # This capture was waiting for room in the queue when pause() emptied it, so it went into the empty
                # queue: drop it (it is not counted as played; the resume pushes it again in its place).
                try:
                    self.source.clear_queue()
                except Exception:
                    pass

    async def _drain(self) -> None:
        """wait_for_playout(), but a pause in between (clear_queue releases the wait) waits for resume() and pushes
        the unplayed part again, so the item only ends once all of it has really played."""
        while True:
            await self._flush()
            await self.source.wait_for_playout()
            now = self._now
            if self.closed or not self.paused and (now is None or now["cursor"] * 2 >= len(now["pcm"])):
                return

    def _played_samples(self, queued: float) -> Optional[int]:
        now = self._now
        if now is None or not now["rate"]:
            return None
        return max(0, now["cursor"] - int(round(queued * now["rate"])))

    def pause(self) -> Optional[Dict]:
        """Barge-in, step 1: hold playback now (the track's queue is emptied) and move the cursor back to what has
        really played (rounded down to a 20 ms frame: a resume may repeat up to 20 ms, never skips). Returns
        {rid, played_ms, queued_ms}, or None when nothing is playing (or already paused)."""
        if self.closed or self.paused or not self.playing or self._now is None:
            return None
        now = self._now
        queued = getattr(self.source, "queued_duration", 0.0)
        played = self._played_samples(queued)
        self.paused = True
        self._resumed.clear()
        try:
            self.source.clear_queue()
        except Exception:
            pass
        if played is not None and now["frame"]:
            now["cursor"] = played - played % now["frame"]
        self.pauses += 1
        return {"rid": now["rid"], "ack": now["ack"],
                "played_ms": int(now["cursor"] * 1000 / now["rate"]) if now["rate"] else 0,
                "queued_ms": int(queued * 1000)}

    def resume(self) -> Optional[Dict]:
        """Barge-in, not committed: play on from the cursor (the exact played position). None if not paused."""
        if not self.paused:
            return None
        self.paused = False
        self._resumed.set()
        now = self._now
        return {"rid": now["rid"] if now else None,
                "from_ms": int(now["cursor"] * 1000 / now["rate"]) if now and now["rate"] else 0}

    def speaking_or_tail(self) -> bool:
        """Playing (or paused), or within tail_s after playout: a barge-in candidate starts here (guard flag aside)."""
        return self.playing or time.perf_counter() < self.guard_until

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
        played = self._played_samples(queued)
        if played is not None:
            played_ms = int(played * 1000 / now["rate"])
        received_ms = None
        if now is not None:
            total = self._total_samples(now["item"])
            rate = now["rate"] or getattr(now["item"], "sample_rate", 0)
            total_ms = int(total * 1000 / rate) if total is not None and rate else None
            if hasattr(now["item"], "audio_bytes") and rate:   # a stream cut while still arriving: a lower bound
                received_ms = int(now["item"].audio_bytes / 2 * 1000 / rate)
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
            self._texts.pop(id(item), None)
            if isinstance(item, asyncio.Future):
                item.cancel()
            if not isinstance(item, _Ack):
                dropped.append(rid)
                if self.on_item_done is not None:
                    try:
                        self.on_item_done(rid, {"tts": "dropped", "interrupted": True})
                    except Exception:
                        pass
            self.pending -= 1
            self._queue.task_done()
        live = cur is not None and not cur.done()
        if live:
            cur.cancel()
        self.paused = False
        self._resumed.set()
        self._reply_ready = None
        self.playing = False
        await asyncio.gather(*([cur] if live else []), *tasks, return_exceptions=True)
        self.playing = False
        self.guard_until = 0.0   # after the cut item's own finally (which sets a tail): the user is speaking
        cut = now is not None and live and not now["ack"] and not now["end_sent"]
        for rid, played in ([(now["rid"], played_ms)] if cut else []) + [(r, 0) for r in dropped]:
            mine = rid == (now or {}).get("rid") and cut
            await self._send({"type": "reply_audio_done", "id": rid, "interrupted": True, "played_ms": played or 0,
                              "total_ms": total_ms if mine else None}, rid)
            if self.on_interrupted is not None:
                try:
                    self.on_interrupted(rid, played or 0, total_ms if mine else None, received_ms if mine else None)
                except Exception as err:
                    logger.warning("%s interrupted-reply report failed (%s)", rid, type(err).__name__)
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
        if ack.line:
            await self._play_line(rid, ack, frames)
            return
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
                            await self._push(_faded(tail, j, ACK_FADE_FRAMES))
                        if i == 0:
                            self.stats.ack_after_s.append(time.perf_counter() - ended)
                        cut = True
                        break
                await self._push(frame)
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
            await self._drain()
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

    async def _play_line(self, rid: str, line: "_Ack", frames: list) -> None:
        """Step 9: a pre-made failure line, played in full (at most ACK_LEAD_S queued ahead); no ack stats."""
        self.playing = True
        try:
            for frame in frames:
                if self.closed:
                    return
                await self._push(frame)
                while getattr(self.source, "queued_duration", 0.0) > ACK_LEAD_S and not self.closed:
                    await asyncio.sleep(0.01)
            if self.closed:
                return
            await self._drain()
            self.stats.lines_played += 1
            logger.info("%s line played (%.2f s of audio)", rid, len(line.pcm) / 2 / line.rate)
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
                await self._push(frame)
                if first:
                    first = False
                    after = time.perf_counter() - ended
                    self.stats.first_audio_after_s.append(after)
                    if self._now is not None:
                        self._now["first_frame_s"], self._now["gaps"] = after, 0   # REST: all audio at once
                    logger.info("%s tts %.2f s (%.2f s of audio) | speech ended -> first audio %.2f s", rid,
                                speech.tts_ms / 1000, len(speech.pcm) / 2 / speech.sample_rate, after)
            if not self.closed:
                await self._drain()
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
                # TODO(normal path, not fixed here): livekit rtc 1.2.1's AudioSource.queued_duration is a Python-side
                # estimate that never floors at 0, so after one stall it under-reports for the rest of the session.
                # The gap count here, the ack lead (ACK_LEAD_S) and the "ack's last frames" waits all trust it.
                # test_loopback.py's Sender keeps its own QueueModel for this reason.
                queued, waited_from = getattr(self.source, "queued_duration", 0.0), time.perf_counter()
                pauses = self.pauses
                try:
                    chunk = await chunks.__anext__()
                except StopAsyncIteration:
                    break
                waited = time.perf_counter() - waited_from
                if (after is not None and pauses == self.pauses and not self.paused
                        and waited > queued + self.GAP_SLACK_S):
                    gaps += 1   # the track ran dry before this chunk came: an audible underrun
                    if self._now is not None:
                        self._now["gaps"] = gaps
                    logger.warning("%s playout gap %d: waited %.0f ms for the next TTS chunk with only %.0f ms queued "
                                   "on the track (queue now %.0f ms)", rid, gaps, waited * 1000, queued * 1000,
                                   getattr(self.source, "queued_duration", 0.0) * 1000)
                data = rest + chunk
                full = len(data) - len(data) % step
                rest = data[full:]
                for frame in pcm_frames(data[:full], rate):
                    if self.closed:
                        break
                    await self._push(frame)
                    if after is None:
                        after = time.perf_counter() - ended
                        self.stats.first_audio_after_s.append(after)
                        if self._now is not None:
                            self._now["first_frame_s"], self._now["gaps"] = after, 0
            if rest and not self.closed:
                for frame in pcm_frames(rest, rate):   # the last frame, padded with silence
                    await self._push(frame)
            if self.closed:
                return
            await self._drain()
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
            await self._send({"type": "reply_audio_done", "id": rid, "tts_total_ms": stream.total_ms, "gaps": gaps,
                              **({"tts_error": stream.error} if stream.broken else {})}, rid)
        finally:
            self.playing = False
            self.guard_until = time.perf_counter() + self.tail_s

    async def close(self) -> None:
        """The session is over: stop playback, cancel every open stream (nothing more is fetched or billed), never
        start a queued one, close the HTTP session. Safe to call twice."""
        self.closed = True
        self.playing = False
        self.paused = False
        self._resumed.set()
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


def speech_dbfs(pcm: bytes, rate: int, seconds: float, skip_end_s: float = 0.0) -> float:
    """RMS level, in dBFS, of the `seconds` of 16-bit mono PCM that end skip_end_s before its end (the speech: not
    the VAD's prefix padding before it, nor a trailing silence after it)."""
    import numpy as np
    a = np.frombuffer(pcm, dtype=np.int16)
    end = len(a) - int(skip_end_s * rate)
    a = a[max(0, end - max(1, int(seconds * rate))):max(0, end)].astype(np.float64)
    if not len(a):
        return -120.0
    rms = float(np.sqrt(np.mean(a * a)))
    return 20 * np.log10(rms / 32768) if rms > 0 else -120.0


def count_words(text: str) -> int:
    return sum(1 for w in (text or "").split() if any(c.isalpha() for c in w))


def word_tokens(text: str) -> List[str]:
    """Lower-case words (letters / digits of any script; punctuation dropped), only those with a letter."""
    import unicodedata
    t = unicodedata.normalize("NFKC", text or "").lower()
    words, cur = [], []
    for ch in t + " ":
        if unicodedata.category(ch)[0] in "LMN":   # letters, marks (Devanagari / Bengali vowel signs), digits
            cur.append(ch)
        elif cur:
            words.append("".join(cur))
            cur = []
    return [w for w in words if any(ch.isalpha() for ch in w)]


# Function words left out of the own-echo share: a user's real request about the reply ("jaipur mein ke ...", "hawa
# mahal tha") shares these with any Hinglish reply, which made real interruptions look like echo.
ECHO_STOPWORDS = frozenset("""
a an the is are was were be been am to of in on at for from by with and or but if so it this that these those
i you he she we they me my your our his her its their do does did not no yes ok okay
ka ke ki ko ne se me mein main par pe hai hain tha thi the ho hoga hogi hua hui aur ya bhi to toh hi
yeh ye woh wo vo is us in un jo kya kaise kab kahan kyun kaun nahi nahin na haan han ji hum aap tum
""".split())


def content_words(tokens: List[str]) -> List[str]:
    return [w for w in tokens if w not in ECHO_STOPWORDS]


def own_words(heard: List[str], reply: List[str]) -> int:
    """How many of the heard words are words of the reply: equal, or (4+ letters) a close spelling of one (STT
    spells names differently: "banjaara" / "banjara")."""
    from difflib import SequenceMatcher
    vocab = set(reply)
    n = 0
    for w in heard:
        if w in vocab or (len(w) >= 4 and any(len(r) >= 4 and SequenceMatcher(None, w, r).ratio() >= 0.8
                                              for r in vocab)):
            n += 1
    return n


async def sarvam_word_check(pcm: bytes) -> Tuple[Optional[List[str]], str]:
    """The barge-in check: Sarvam STT (the same call as an utterance's) on the speech so far -> (its word tokens,
    "") or (None, error code). The tokens stay in memory (counted and compared, never logged)."""
    try:
        out = await asyncio.to_thread(stt_compare.sarvam_stt, pcm)
        return word_tokens(out.get("text") or ""), ""
    except Exception as err:
        return None, (getattr(err, "code", None) or str(err) or type(err).__name__)[:40]


class BargeIn:
    """Step 7, BARGE_IN=1: decides about speech that starts while the agent speaks (run_vad calls start / progress /
    end). One candidate at a time (the VAD has one utterance at a time). Logs every decision with its level (dBFS)
    and the Sarvam checks with their count in the last minute. Never logs words."""

    def __init__(self, speaker: "Speaker", stop_acks: Callable[[], int],
                 check: Callable[[bytes], Awaitable[Tuple[Optional[List[str]], str]]] = sarvam_word_check,
                 pause_s: float = BARGE_IN_PAUSE_S, commit_s: float = BARGE_IN_COMMIT_S,
                 min_dbfs: float = BARGE_IN_MIN_DBFS, min_words: int = BARGE_IN_MIN_WORDS,
                 resume_s: float = BARGE_IN_RESUME_S, checks_per_min: int = BARGE_IN_CHECKS_PER_MIN,
                 max_checks: int = BARGE_IN_MAX_CHECKS, recheck_s: float = BARGE_IN_RECHECK_S,
                 check_wait_s: float = BARGE_IN_CHECK_WAIT_S, echo_match: Optional[float] = BARGE_IN_ECHO_MATCH,
                 echo_window_s: float = BARGE_IN_ECHO_WINDOW_S, echo_recheck_s: float = BARGE_IN_ECHO_RECHECK_S,
                 echo_max_checks: int = BARGE_IN_ECHO_MAX_CHECKS,
                 now: Callable[[], float] = time.perf_counter, budget: Optional["SttBudget"] = None):
        self.speaker, self.stop_acks, self.check = speaker, stop_acks, check
        self.budget = budget   # step 9: the session's STT cap (a check counts as an STT call)
        self.pause_s, self.commit_s, self.min_dbfs, self.min_words = pause_s, commit_s, min_dbfs, min_words
        self.resume_s, self.checks_per_min, self.max_checks, self.recheck_s = resume_s, checks_per_min, max_checks, recheck_s
        # None, 0 or a share outside (0, 1] = the own-echo check is off (never "everything is echo")
        echo_match = echo_match if echo_match is not None and 0 < echo_match <= 1 else None
        self.check_wait_s, self.echo_match, self.echo_window_s = check_wait_s, echo_match, echo_window_s
        self.echo_recheck_s, self.echo_max_checks = echo_recheck_s, echo_max_checks
        self.now = now
        self.check_times: deque = deque()   # when each Sarvam check started (the per-minute cap)
        self.c: Optional[Dict] = None        # the current candidate
        self.tasks: set = set()
        self.counts = {"candidates": 0, "pauses": 0, "commits": 0, "resumes": 0, "ignored": 0, "checks": 0,
                       "capped": 0, "below_bar": 0, "echo": 0, "resume_waits": 0}

    def _spawn(self, coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)
        return task

    def committed(self) -> bool:
        return bool(self.c and self.c["committed"])

    def start(self, t: float) -> bool:
        """Speech started (VAD time t). True = a candidate (the agent is speaking or just stopped)."""
        if not self.speaker.speaking_or_tail():
            self.c = None
            return False
        self.counts["candidates"] += 1
        self.c = {"t": t, "paused": False, "committed": False, "checks": 0, "last_check_s": 0.0, "task": None,
                  "level": None, "words": None, "pause_info": None, "playing": self.speaker.playing, "echo": 0}
        return True

    def _checks_last_min(self) -> int:
        cutoff = self.now() - 60.0
        while self.check_times and self.check_times[0] < cutoff:
            self.check_times.popleft()
        return len(self.check_times)

    def progress(self, speech_s: float, buf: List[bytes], rate: int, silence_s: float = 0.0) -> None:
        """Each VAD window while the candidate speaks: speech_s = speech so far (without a trailing silence of
        silence_s). Never blocks (checks and resumes are tasks)."""
        c = self.c
        if c is None or c["committed"]:
            return
        if not c["paused"] and speech_s >= self.pause_s:
            c["paused"] = True
            pcm = b"".join(buf)
            level = speech_dbfs(pcm, rate, speech_s, silence_s)
            info = self.speaker.pause()
            if info is not None:
                self.counts["pauses"] += 1
                c["pause_info"] = info
                logger.info("barge-in: pause at speech %.2f s, level %.1f dBFS (bar %.1f) | %s%s played %d ms",
                            speech_s, level, self.min_dbfs, info["rid"], " (ack)" if info["ack"] else "",
                            info["played_ms"])
                self._spawn(self._resume_later(c))
            else:
                logger.info("barge-in: speech %.2f s, level %.1f dBFS: nothing playing to pause", speech_s, level)
        if c["echo"]:   # the last check heard the agent itself: slower re-checks on the latest speech only
            due = c["checks"] < self.echo_max_checks and speech_s >= c["last_check_s"] + self.echo_recheck_s
        else:
            due = (c["checks"] == 0 and speech_s >= self.commit_s) or (
                0 < c["checks"] < self.max_checks and speech_s >= c["last_check_s"] + self.recheck_s)
        if not due or c["task"] is not None:
            return
        pcm = b"".join(buf)
        level = speech_dbfs(pcm, rate, speech_s, silence_s)
        c["level"] = level
        if level < self.min_dbfs:
            if c["checks"] == 0 and not c.get("below_logged"):
                c["below_logged"] = True
                self.counts["below_bar"] += 1
                logger.info("barge-in: speech %.2f s, level %.1f dBFS below the bar %.1f: no check", speech_s, level,
                            self.min_dbfs)
            return
        if self._checks_last_min() >= self.checks_per_min:
            c["checks"] = max(self.max_checks, self.echo_max_checks)   # no more tries for this candidate
            self.counts["capped"] += 1
            logger.info("barge-in: speech %.2f s, level %.1f dBFS: Sarvam check skipped (cap %d a minute reached)",
                        speech_s, level, self.checks_per_min)
            return
        if self.budget is not None and not self.budget.take("barge"):   # the session's STT cap: it is ending
            c["checks"] = max(self.max_checks, self.echo_max_checks)
            self.counts["capped"] += 1
            return
        if c["echo"]:
            end = len(pcm) - int(silence_s * rate) * 2
            pcm = pcm[max(0, end - int(self.echo_window_s * rate) * 2):max(0, end)]
        c["checks"] += 1
        c["last_check_s"] = speech_s
        self.check_times.append(self.now())
        self.counts["checks"] += 1
        self.counts["check_audio_ms"] = self.counts.get("check_audio_ms", 0) + len(pcm) * 1000 // (2 * rate)
        c["task"] = self._spawn(self._check(c, pcm, speech_s, level))

    async def _check(self, c: Dict, pcm: bytes, speech_s: float, level: float) -> None:
        started = self.now()
        try:
            tokens, error = await self.check(pcm)
        finally:
            c["task"] = None
        ms = int((self.now() - started) * 1000)
        n = self._checks_last_min()
        if tokens is None:
            logger.info("barge-in: Sarvam check %d failed (%s) after %d ms | %d checks in the last minute (cap %d)",
                        c["checks"], error, ms, n, self.checks_per_min)
            return
        words = len(tokens)
        reply = self.speaker.current_text()
        reply_tokens = word_tokens(reply) if reply else []
        mine = own_words(tokens, reply_tokens) if reply_tokens and tokens else 0
        outside = words - mine
        c["words"] = words
        # The echo share counts content words only (ECHO_STOPWORDS left out of both sides). Off: echo_match is None.
        heard_c = content_words(tokens) if self.echo_match is not None else []
        mine_c = own_words(heard_c, reply_tokens) if reply_tokens and heard_c else 0
        if heard_c and mine_c / len(heard_c) >= self.echo_match:
            c["echo"] += 1
            self.counts["echo"] += 1
            logger.info("barge-in: Sarvam check %d: looks like own echo (%d of %d words) in %d ms (speech %.2f s, "
                        "level %.1f dBFS) -> no commit | %d checks in the last minute (cap %d)", c["checks"], mine_c,
                        len(heard_c), ms, speech_s, level, n, self.checks_per_min)
            return
        c["echo"] = 0
        ok = outside >= self.min_words
        logger.info("barge-in: Sarvam check %d: %d words (%d of them in the reply) in %d ms (speech %.2f s, level "
                    "%.1f dBFS) -> %s | %d checks in the last minute (cap %d)", c["checks"], words, mine, ms, speech_s,
                    level, "commit" if ok else f"fewer than {self.min_words} of the user's", n, self.checks_per_min)
        if ok and not c["committed"] and self.c is c:
            await self._commit(c, speech_s, level, outside)

    async def _commit(self, c: Dict, speech_s: float, level: float, words: int) -> None:
        c["committed"] = True
        self.counts["commits"] += 1
        acks = self.stop_acks()
        result = await self.speaker.interrupt()
        logger.info("barge-in: COMMIT (speech %.2f s, level %.1f dBFS, bar %.1f, %d words) | %s | ack timers stopped "
                    "%d", speech_s, level, self.min_dbfs, words,
                    (f"{result['rid']}{' (ack)' if result['ack'] else ''} stopped: played {result['played_ms']} of "
                     f"{result['total_ms']} ms, {len(result['dropped'])} queued dropped, stopped in "
                     f"{result['done_ms']:.1f} ms") if result else "nothing was playing", acks)

    async def _resume_later(self, c: Dict) -> None:
        await asyncio.sleep(self.resume_s)
        # Never resume while a check is running (it may commit a moment later): wait for it, at most check_wait_s
        # in all (a hung check), then resume.
        deadline = self.now() + self.check_wait_s
        waited = False
        while not c["committed"] and c["task"] is not None and not c["task"].done() and self.now() < deadline:
            if not waited:
                waited = True
                self.counts["resume_waits"] += 1
                logger.info("barge-in: resume due, Sarvam check %d still running: waiting (at most %.1f s)",
                            c["checks"], self.check_wait_s)
            try:
                await asyncio.wait_for(asyncio.shield(c["task"]), max(0.0, deadline - self.now()))
            except (asyncio.TimeoutError, Exception):
                pass
        if c["committed"]:
            return
        if waited and c["task"] is not None and not c["task"].done():
            logger.info("barge-in: Sarvam check %d still running after %.1f s: resuming anyway", c["checks"],
                        self.check_wait_s)
        info = self.speaker.resume()
        if info is not None:
            self.counts["resumes"] += 1
            level = "-" if c["level"] is None else f"{c['level']:.1f} dBFS"
            logger.info("barge-in: resume after %.1f s (not committed: level %s, bar %.1f, words %s, checks %d) | %s "
                        "from %d ms", self.resume_s, level, self.min_dbfs,
                        "-" if c["words"] is None else c["words"], c["checks"], info["rid"], info["from_ms"])

    async def end(self, speech_s: float, buf: List[bytes], rate: int, silence_s: float = 0.0) -> bool:
        """The candidate's speech ended: True = keep it (committed; it goes to STT and the brain as usual)."""
        c = self.c
        if c is None:
            return True
        task = c["task"]
        if task is not None and not c["committed"]:
            try:
                await asyncio.wait_for(asyncio.shield(task), BARGE_IN_END_WAIT_S)
            except (asyncio.TimeoutError, Exception):
                pass
        self.c = None
        if c["committed"]:
            return True
        self.counts["ignored"] += 1
        level = speech_dbfs(b"".join(buf), rate, speech_s, silence_s) if buf else -120.0
        logger.info("barge-in: not committed, speech ignored (speech %.2f s, level %.1f dBFS, bar %.1f, words %s, "
                    "checks %d)%s", speech_s, level, self.min_dbfs, "-" if c["words"] is None else c["words"],
                    c["checks"], "" if c["paused"] else " | never paused")
        return False

    def summary(self) -> str:
        k = self.counts
        return (f"barge-in: {k['candidates']} candidates, {k['pauses']} paused, {k['commits']} committed, "
                f"{k['resumes']} resumed ({k['resume_waits']} waited for a check), {k['ignored']} ignored | Sarvam "
                f"checks {k['checks']} ({k['echo']} own echo, {k['capped']} capped, {k['below_bar']} below the bar "
                f"{self.min_dbfs:.1f} dBFS)")

    async def close(self) -> None:
        for task in list(self.tasks):
            task.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)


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
                              slot: Optional[Slot] = None, turns: Optional[BrainTurns] = None,
                              on_stt: Optional[Callable[[str, bool, Optional[str]], None]] = None,
                              turnlog: Optional[TurnLog] = None) -> None:
    """STT (both providers with STT_COMPARE=1) -> one log line, one transcript message, the .txt when
    saving; then the Sarvam text goes to the brain in order (turns)."""
    text, language = "", None
    try:
        pin = _stt_pin(slot)
        results = await (transcribe_both(pcm, pin=pin) if pin else transcribe_both(pcm))   # no pin: the call as before
        line = describe if LOG_TRANSCRIPTS else describe_counts   # words only with VOICE_LOG_TRANSCRIPTS=1
        logger.info("%s %s", uid, " | ".join(line(name, r) for name, r in results.items()))
        for name, r in results.items():
            if r["error"]:
                stats.stt_errors[name] = stats.stt_errors.get(name, 0) + 1
            else:
                stats.stt_seconds.setdefault(name, []).append(r["seconds"])
        sarvam = results.get("sarvam") or {}
        stats.stt_calls += 1
        stats.stt_audio_s += len(pcm) / 2 / SAMPLE_RATE
        if turnlog:   # counts and codes only
            turnlog.add(uid, pieces=1, audio_ms=len(pcm) * 1000 // (2 * SAMPLE_RATE),
                        stt_ms=int((sarvam.get("seconds") or 0) * 1000),
                        **({"stt_error": str(sarvam["error"])[:60]} if sarvam.get("error") else {}),
                        **({"echo": True} if sarvam.get("echo") else {}),
                        **({"language": str(sarvam["language"])[:12]} if sarvam.get("language") else {}))
        if not sarvam.get("error") and not sarvam.get("echo"):
            text, language = sarvam.get("text") or "", sarvam.get("language")
        if on_stt:   # step 9 (Health): a failed Sarvam call plays a line / ends the session after several in a row
            on_stt(uid, not sarvam.get("error"), sarvam.get("language"))
        if turns and sarvam.get("error"):
            turns.debug_report(uid, "stt", sarvam["error"], pcm, ended)
        elif turns and debug_store_on():
            turns.debug_pieces[uid] = {"pcm": pcm, "stt_ms": int((sarvam.get("seconds") or 0) * 1000)}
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


async def heartbeat(send: Callable[[str], Awaitable[None]], running: Callable[[], bool],
                    every: float = HEARTBEAT_S, extra: Optional[Dict] = None) -> None:
    """{"type": "alive"} every `every` s while running() (the page's dead-agent check). A failed send is skipped.
    extra: more fields in each one (echo mode: {"echo": mode}, so a page that joined late still shows the badge)."""
    message = json.dumps({"type": "alive", **(extra or {})})
    while running():
        try:
            await send(message)
        except Exception:
            pass   # e.g. the room is closing; the next one tries again
        await asyncio.sleep(every)


def session_record(stats: SessionStats, minutes: float, end_reason: Optional[str], turns: int,
                   health: Optional[Dict] = None, budget: Optional[SttBudget] = None,
                   barge: Optional[Dict] = None, reconnect_waits: int = 0) -> Dict:
    """Step 9: the `voice_session {json}` record: counts, timings and codes only (never words)."""
    def avg_ms(xs: List[float]) -> Optional[int]:
        return int(sum(xs) / len(xs) * 1000) if xs else None
    barge = barge or {}
    return {
        "minutes": round(minutes, 2), "end_reason": end_reason, "turns": turns,
        "audio_s": round(stats.audio_s, 1), "speech_s": round(stats.speech_s, 1), "utterances": stats.utterances,
        "dropped": stats.dropped, "ignored": stats.ignored,
        "stt_calls": stats.stt_calls + barge.get("checks", 0), "stt_utterance_calls": stats.stt_calls,
        "stt_barge_checks": barge.get("checks", 0),
        "stt_audio_s": round(stats.stt_audio_s + barge.get("check_audio_ms", 0) / 1000, 1),
        "stt_errors": sum(stats.stt_errors.values()), "stt_avg_ms": avg_ms(stats.stt_seconds.get("sarvam", [])),
        "stt_cap": budget.per_min if budget else None, "stt_cap_refused": budget.refused if budget else 0,
        "brain_turns": len(stats.brain_s), "brain_errors": stats.brain_errors, "brain_skipped": stats.brain_skipped,
        "brain_avg_ms": avg_ms(stats.brain_s), "reply_after_avg_ms": avg_ms(stats.reply_after_s),
        "tts_calls": stats.tts_calls, "tts_chars": stats.tts_chars, "tts_audio_s": round(stats.tts_audio_s, 1),
        "tts_errors": stats.tts_errors, "tts_first_avg_ms": avg_ms(stats.tts_s),
        "first_audio_avg_ms": avg_ms(stats.first_audio_after_s),
        "acks": len(stats.ack_after_s), "acks_cut": stats.acks_cut, "lines": stats.lines_played,
        **{f"health_{k}": v for k, v in (health or {}).items()},
        **{f"barge_{k}": v for k, v in barge.items() if k not in ("checks", "check_audio_ms")},
        "reconnect_waits": reconnect_waits,
    }


def echo_disabled_line(mode: str) -> str:
    """The one startup line: what echo mode turned off (with the value it overrode) and what stays on."""
    def was(name: str) -> str:
        value = ECHO_FORCED_OFF.get(name, "")
        return f" (was {value})" if value else ""
    off = ["brain / itinerary / tools (brain_client not imported, /internal/voice/turn never called)",
           "backend warm-up", f"barge-in{was('BARGE_IN')}", f"stt compare{was('STT_COMPARE')}",
           f"acks{was('ACK_AFTER_S')}", "health failure lines", f"voice debug store{was('VOICE_DEBUG_STORE')}",
           "tts REST fallback"]
    if mode == "raw":
        off += ["VAD", "STT", "TTS", f"speak guard{was('SPEAK_GUARD')}"]
    kept = (f"stt cap {STT_PER_MIN}/min, turn log, heartbeat, idle {IDLE_TIMEOUT_S:.0f} s, max {MAX_SESSION_S:.0f} s"
            + ("" if mode == "raw" else f", speak guard {'on' if SPEAK_GUARD else 'OFF (SPEAK_GUARD=0)'}"))
    return f"ECHO MODE {mode}: disabled {', '.join(off)} | kept: {kept}"


@server.rtc_session(agent_name=echo_config.agent_name())
async def entrypoint(ctx: JobContext):
    if ECHO_MODE is not None:   # VOICE_ECHO_MODE=1: the transport alone; everything below is bypassed, not removed
        import echo_session   # its own module; it uses this module's classes (passed in, never re-imported)
        await echo_session.run(ctx, ECHO_MODE, sys.modules[__name__])
        return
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
    logger.info("session %s %s", room_name, privacy_line())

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
    def report_interrupted(rid: str, played_ms: int, total_ms: Optional[int], received_ms: Optional[int]) -> None:
        """Stage 3: the backend shortens this reply in the conversation memory to roughly the part heard."""
        if not user_id:
            return
        payload = {"user_id": user_id, "conversation_id": room_name, "utterance_id": rid, "played_ms": played_ms,
                   "total_ms": total_ms, "received_ms": received_ms}

        async def send() -> None:
            try:
                res = await asyncio.to_thread(brain_client.reply_interrupted, payload)
                logger.info("%s memory: %s", rid, "shortened to the part heard" if res.get("found")
                            else "reply not in memory (nothing to shorten)")
            except Exception as err:
                logger.warning("%s memory not shortened (%s)", rid, getattr(err, "code", type(err).__name__))
        spawn(send())

    turnlog = TurnLog()   # step 9: voice_turn {json} per turn (counts, timings, codes; never words)
    session_started = time.perf_counter()

    def item_done(rid: str, info: Dict) -> None:
        turnlog.item_done(rid, info)
        if info.get("tts_error") and info["tts_error"] not in ("tts_disabled", "empty_text"):
            turns.debug_report(rid, "tts", info["tts_error"])   # VOICE_DEBUG_STORE only

    speaker = Speaker(source, publish, stats, on_interrupted=report_interrupted, on_item_done=item_done)
    logger.info("tts: %s", "HTTP stream (24000 Hz)" if speaker.streaming else "REST")
    page = PageContext(trip_id)   # the page's voice_context (hints); until the first one, the token's trip
    ending: Dict[str, Optional[str]] = {"reason": None}

    def on_brain_error(code: str) -> None:
        if code in END_SESSION_CODES:   # every further sentence would fail too (and still cost STT)
            spawn(end_session(code))

    # Cached acknowledgements (acks.py): files only, read once per session; a missing one = no ack in that language.
    ack_audio = acks.load(source.sample_rate) if ACK_AFTER_S > 0 else {}
    ack_texts = acks.texts()   # what each ack says (barge-in's own-words check)

    def play_ack(rid: str, lang: str, ended: float) -> bool:
        pcm = ack_audio.get(lang) or ack_audio.get("hi")
        text = (ack_texts.get(lang if lang in ack_audio else "hi") or ("", ""))[1]
        return bool(pcm) and speaker.ack(rid, pcm, source.sample_rate, ended, text)

    # Step 9: pre-made failure lines (acks.py, files only; a missing file = that failure is shown on the page only).
    line_audio = acks.load_lines(source.sample_rate)
    line_texts = acks.line_texts()

    def play_line(rid: str, name: str, lang: str) -> bool:
        langs = line_audio.get(name) or {}
        use = lang if lang in langs else "hi"
        pcm = langs.get(use)
        text = ((line_texts.get(name) or {}).get(use) or ("", ""))[1]
        return bool(pcm) and speaker.line(rid, pcm, source.sample_rate, text)

    health = Health(play_line, lambda reason: spawn(end_session(reason)), context=page.snapshot)
    turns = BrainTurns(call_brain, publish, stats, user_id, trip_id, conversation_id=room_name, speak=speaker.say,
                       context=page.snapshot, on_error=on_brain_error, ack=play_ack if ack_audio else None,
                       health=health, turnlog=turnlog)
    logger.info("ack after %.1f s from end of speech (default %.1f; min %.1f s after the brain call starts): %s | "
                "VAD min silence %.2f s", ACK_AFTER_S, ACK_AFTER_DEFAULT_S, ACK_MIN_AFTER_BRAIN_S,
                ", ".join(sorted(ack_audio)) or "off", MIN_SILENCE_S)
    # Step 9: the session's STT cap (utterances + barge-in checks); reaching it ends the session with a spoken line.
    budget = SttBudget(STT_PER_MIN, on_exceeded=lambda: spawn(end_session("stt_limit", line_name="stt_limit")))
    logger.info("stt cap: %d calls a minute (utterances + barge-in checks)", STT_PER_MIN)
    barge = BargeIn(speaker, turns.stop_acks, budget=budget) if BARGE_IN else None
    if barge is not None:
        logger.info("barge-in ON: pause at %.2f s of speech; commit at %.2f s if level >= %.1f dBFS and Sarvam hears "
                    ">= %d words; else resume after %.1f s (waits at most %.1f s for a running check) | checks capped "
                    "at %d a minute | own-echo check %s | headphones recommended; with speakers keep BARGE_IN=0 "
                    "unless browser echo cancellation is verified", BARGE_IN_PAUSE_S, BARGE_IN_COMMIT_S,
                    BARGE_IN_MIN_DBFS, BARGE_IN_MIN_WORDS, BARGE_IN_RESUME_S, BARGE_IN_CHECK_WAIT_S,
                    BARGE_IN_CHECKS_PER_MIN,
                    f"at {BARGE_IN_ECHO_MATCH:.0%}" if BARGE_IN_ECHO_MATCH is not None else "off")
    controls: set[asyncio.Task] = set()
    limits = SessionLimits(busy=lambda: stats.speaking or turns.busy() or speaker.busy() or bool(controls))
    data_rate = DataRate()

    def spawn(coro) -> asyncio.Task:
        task = asyncio.create_task(coro)
        tasks.add(task)
        task.add_done_callback(tasks.discard)
        return task

    async def end_session(reason: str, line_name: Optional[str] = None) -> None:
        """Tell the page why (it shows it), then close the room for everyone (the mic stops) and finish.
        line_name: a pre-made line to say first (e.g. stt_limit); waits for it at most 10 s."""
        if ending["reason"]:
            return
        ending["reason"] = reason
        turns.closed = True   # queued turns are skipped from now on
        logger.info("session %s: ending (%s)", room_name, reason)
        if line_name and play_line("end", line_name, health.language()):
            try:
                await asyncio.wait_for(speaker.idle(), timeout=10)
            except asyncio.TimeoutError:
                pass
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

    async def send_alive(message: str) -> None:
        await ctx.room.local_participant.publish_data(message, reliable=True, topic=CONTROL_TOPIC)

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
        if not budget.take("utterance"):   # over the STT cap: no STT call; the slot resolves (the session is ending)
            task = asyncio.create_task(turns.handle(slot, uid, "", None, 0, ended))
            stt_tasks.add(task)
            task.add_done_callback(stt_tasks.discard)
            return
        task = asyncio.create_task(transcribe_and_send(uid, pcm, ended, stats, saver, publish, slot, turns,
                                                       on_stt=health.stt, turnlog=turnlog))
        stt_tasks.add(task)
        task.add_done_callback(stt_tasks.discard)

    def start_track(track: rtc.Track) -> None:
        if track.kind != rtc.TrackKind.KIND_AUDIO or track.sid in started:
            return
        started.add(track.sid)
        logger.info("listening to a mic track (debug wav %s)", "on" if DEBUG_WAV else "off")
        if barge is not None:   # BARGE_IN=1: speech while speaking is decided by the barge-in rules
            spawn(run_vad(mic_frames(track), vad, stats, saver, on_utterance, activity=limits.touch, barge=barge,
                          gate=turns))
        else:                   # default: the speak guard, unchanged
            spawn(run_vad(mic_frames(track), vad, stats, saver, on_utterance, ignore=speaker.guarded,
                          activity=limits.touch, gate=turns))

    # A LiveKit reconnect must not end the session: only a deliberate leave ends it at once (LeaveGrace).
    grace = LeaveGrace(lambda: len(ctx.room.remote_participants), lambda why: ctx.shutdown(reason=why))

    def on_participant_left(p: rtc.RemoteParticipant) -> None:
        grace.left(getattr(p, "disconnect_reason", None))

    def on_participant_joined(_p: rtc.RemoteParticipant) -> None:
        grace.joined()

    async def log_summary() -> None:
        # The user left: queued brain turns are skipped (nothing acts for a user who is gone); a turn
        # already at the brain finishes. Then the call's memory and pending items are cleared, as /ws/voice
        # does when its socket closes. LiveKit allows ~10 s for all of this.
        turns.closed = True
        grace.cancel()
        ending["reason"] = ending["reason"] or "user left"   # stops watch_limits
        if barge is not None:
            await barge.close()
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
        if barge is not None:
            logger.info("session %s %s", room_name, barge.summary())
        turnlog.flush()
        logger.info("voice_session %s", json.dumps(session_record(
            stats, minutes=(time.perf_counter() - session_started) / 60, end_reason=ending["reason"],
            turns=turnlog.count, health=health.counts(), budget=budget, barge=barge.counts if barge else None,
            reconnect_waits=grace.waits), separators=(",", ":"), sort_keys=True))

    ctx.add_shutdown_callback(log_summary)
    spawn(speaker.warm())   # streaming: the Sarvam connection opens while the room connects (nothing billed)
    spawn(warm_backend())   # the backend opens its OpenAI / DB / Redis connections (nothing billed)
    # Register before connecting so a track that arrives during connect isn't missed.
    ctx.room.on("track_subscribed", lambda track, _pub, _p: start_track(track))
    ctx.room.on("participant_disconnected", on_participant_left)
    ctx.room.on("participant_connected", on_participant_joined)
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
    spawn(heartbeat(send_alive, lambda: not ending["reason"]))
    logger.info("session limits: idle %.0f s, max %.0f s", IDLE_TIMEOUT_S, MAX_SESSION_S)

    # Tracks that were already subscribed before the handler could see them.
    for participant in ctx.room.remote_participants.values():
        for pub in participant.track_publications.values():
            if pub.track is not None:
                start_track(pub.track)


if __name__ == "__main__":
    print(privacy_line(), flush=True)   # at worker start, before LiveKit sets up its logging
    print(f"job runners: {IDLE_RUNNERS} kept warm, {JOB_EXECUTOR.value} each (LIVEKIT_IDLE_RUNNERS, "
          f"LIVEKIT_JOB_EXECUTOR)", flush=True)
    if ECHO_MODE is not None:
        print(echo_disabled_line(ECHO_MODE), flush=True)
        if ECHO_MODE == "raw":
            print(f"ECHO MODE raw: mic read at {RAW_SAMPLE_RATE} Hz, agent track {RAW_SAMPLE_RATE} Hz. HEADPHONES "
                  "REQUIRED: on a laptop speaker the loopback feeds back.", flush=True)
    cli.run_app(server)
