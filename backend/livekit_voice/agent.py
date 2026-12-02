"""LiveKit agent worker (step 2): detect speech with the Silero VAD plugin.

A separate process, not part of the FastAPI app, with its own venv (see README.md).
Start it with backend/run_livekit_agent.ps1 (or: python livekit_voice/agent.py dev).

For every mic track in the room: audio -> Silero VAD stream -> log
"speech started" / "speech ended (duration X.XX s)". Nothing is sent anywhere yet.
With VOICE_DEBUG_WAV=1 each utterance is saved as recordings/<room>/utt-NNN.wav.
"""

import asyncio
import logging
import os
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator, Optional

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import AgentServer, AutoSubscribe, JobContext, JobProcess, cli
from livekit.agents.vad import VADEventType
from livekit.plugins import silero

HERE = Path(__file__).parent
# Same keys file as the backend (LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET).
# A variable already set in the shell wins over .env.
load_dotenv(HERE.parent / ".env")

# ---- Tunable settings -------------------------------------------------------
ACTIVATION_THRESHOLD = 0.6  # silero activation_threshold (deactivation = plugin default, 0.6 - 0.15)
MIN_SILENCE_S = 1.1         # silero min_silence_duration: silence that ends a turn
PREFIX_PADDING_S = 0.5      # silero prefix_padding_duration: audio kept from before speech starts
MAX_SPEECH_S = 30.0         # ours: a longer utterance is closed and a new one starts
MIN_UTTERANCE_S = 0.5       # ours: filter after "speech ended"; shorter = "dropped (too short)"
# min_speech_duration stays at the plugin default (0.05 s) so "speech started" isn't delayed.
# The plugin's own buffer must hold more than one of our pieces; we never use its copy.
MAX_BUFFERED_SPEECH_S = MAX_SPEECH_S + 5
SAMPLE_RATE = 16000         # mic audio is resampled to this (Silero supports 8k/16k)
DEBUG_WAV = os.getenv("VOICE_DEBUG_WAV", "0") == "1"
RECORDINGS = HERE / "recordings"  # gitignored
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
    utterances: int = 0
    dropped: int = 0

    def summary(self) -> str:
        pct = 100 * self.speech_s / self.audio_s if self.audio_s else 0.0
        return (f"audio {self.audio_s:.2f} s, speech {self.speech_s:.2f} s ({pct:.1f}%), "
                f"silence not sent {self.audio_s - self.speech_s:.2f} s, "
                f"{self.utterances} utterances, {self.dropped} dropped")


@dataclass
class UtteranceSaver:
    """Writes recordings/<room>/utt-001.wav, utt-002.wav, ... when enabled."""
    folder: Optional[Path]  # None = saving off
    count: int = field(default=0)

    def save(self, pcm: bytes, sample_rate: int) -> Optional[Path]:
        if self.folder is None:
            return None
        self.folder.mkdir(parents=True, exist_ok=True)
        self.count += 1
        path = self.folder / f"utt-{self.count:03d}.wav"
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # 16-bit
            wav.setframerate(sample_rate)
            wav.writeframes(pcm)
        return path


async def run_vad(frames: AsyncIterator[rtc.AudioFrame], vad: silero.VAD,
                  stats: SessionStats, saver: UtteranceSaver) -> None:
    """Push mic frames through one VAD stream and act on its events."""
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
    offset = 0.0  # plugin speech_duration already given to earlier pieces of this utterance

    async def close_piece(duration: float, t: float, why: str = "") -> None:
        stats.utterances += 1
        stats.speech_s += duration
        logger.info("t=%.2fs speech ended%s (duration %.2f s)", t, why, duration)
        path = await asyncio.to_thread(saver.save, b"".join(buf), rate)
        if path:
            logger.info("  saved %s (%.2f s incl. padding)", path.name, len(b"".join(buf)) / 2 / rate)

    try:
        async for ev in stream:
            if ev.type == VADEventType.START_OF_SPEECH:
                in_speech, offset = True, 0.0
                rate = ev.frames[0].sample_rate
                buf = [f.data.tobytes() for f in ev.frames]
                logger.info("t=%.2fs speech started", ev.timestamp)

            elif ev.type == VADEventType.INFERENCE_DONE and ev.speaking and in_speech:
                buf.extend(f.data.tobytes() for f in ev.frames)
                if ev.speech_duration - offset >= MAX_SPEECH_S:
                    await close_piece(ev.speech_duration - offset, ev.timestamp, " (max length)")
                    offset, buf = ev.speech_duration, []
                    logger.info("t=%.2fs speech started (continues)", ev.timestamp)

            elif ev.type == VADEventType.END_OF_SPEECH and in_speech:
                in_speech = False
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
        pump_task.cancel()
        await asyncio.gather(pump_task, return_exceptions=True)
        await stream.aclose()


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

    def start_track(track: rtc.Track) -> None:
        if track.kind != rtc.TrackKind.KIND_AUDIO or track.sid in started:
            return
        started.add(track.sid)
        logger.info("listening to a mic track (debug wav %s)", "on" if DEBUG_WAV else "off")
        task = asyncio.create_task(run_vad(mic_frames(track), vad, stats, saver))
        tasks.add(task)
        task.add_done_callback(tasks.discard)

    def on_participant_left(_p: rtc.RemoteParticipant) -> None:
        if not ctx.room.remote_participants:
            ctx.shutdown(reason="user left")

    async def log_summary() -> None:
        logger.info("session %s: %s", room_name, stats.summary())

    ctx.add_shutdown_callback(log_summary)
    # Register before connecting so a track that arrives during connect isn't missed.
    ctx.room.on("track_subscribed", lambda track, _pub, _p: start_track(track))
    ctx.room.on("participant_disconnected", on_participant_left)
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("joined room %s", room_name)

    # Tracks that were already subscribed before the handler could see them.
    for participant in ctx.room.remote_participants.values():
        for pub in participant.track_publications.values():
            if pub.track is not None:
                start_track(pub.track)


if __name__ == "__main__":
    cli.run_app(server)
