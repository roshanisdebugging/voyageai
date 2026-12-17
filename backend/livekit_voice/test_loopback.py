"""E3: headless loopback harness for the echo agent. No browser, no human, no backend.

Joins a fresh room as a fake user (a dev_token.py token, which dispatches the agent), publishes known audio, records
what the agent sends back, and prints per-iteration numbers plus min / median / p95. The agent must already be running
with VOICE_ECHO_MODE=1; its ECHO_MODE is read from the agent's own "agent_mode" message (never assumed).

  raw         publishes a 3 s linear sine sweep (100 Hz -> 8 kHz; or --wav), cross-correlates sent vs received:
              round-trip latency (ms) and waveform similarity (normalized correlation peak, 1.0 = identical shape).
  fixed /     publishes --wav (a real spoken clip, required: a sweep is not speech, the VAD ignores it) followed by
  transcript  silence; measures end of input -> first returned agent audio (ms). Also prints the agent's own
              echo_timing numbers (stt / tts_first / first_frame / gaps) and, in transcript mode, what it heard.

What is measured: this process -> LiveKit -> agent -> LiveKit -> this process, network and server included. NOT the
browser's capture / playout or the sound device: a browser on wired headphones adds those on top.

    .venv/Scripts/python test_loopback.py                          # raw mode agent, 5 sweeps
    .venv/Scripts/python test_loopback.py -n 10 --wav clip.wav     # fixed / transcript agent, 10 utterances
    .venv/Scripts/python test_loopback.py --expect raw             # exit 1 if the agent runs another mode

Exit code 1 when an iteration got nothing back, or the agent never said its mode. Thresholds from the brief are
printed (met / MISSED) but never change the exit code: the numbers are what matter, not passing.
Needs only LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET (shell or backend/.env) and the agent venv (numpy).
"""
import argparse
import asyncio
import json
import statistics
import sys
import time
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from livekit import rtc

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dev_token  # noqa: E402

RATE = 48000                 # we publish and record at Opus's own rate
SEND_LEAD_S = 0.04           # audio kept queued on our source ahead of playout (counted in every "sent at" time)
FRAME = RATE // 100          # 10 ms frames
SWEEP_S = 3.0
SWEEP_F0, SWEEP_F1 = 100.0, 8000.0
SWEEP_AMP = 0.5
AGENT_WAIT_S = 30.0
LOUD_DBFS = -50.0            # a received frame louder than this is agent audio (silence is far below)
TAIL_QUIET_S = 1.5           # agent audio quiet this long = its reply ended
REPLY_TIMEOUT_S = 20.0
RAW_WINDOW_S = 3.0           # raw: how long after the sweep ends we keep listening for its echo (max measurable RTT)
GUARD_REST_S = 1.2           # after a reply: the agent's speak-guard tail (0.5 s) plus margin before the next input
THRESHOLDS = {"raw": ("round trip median", 300.0), "fixed": ("end of input -> first audio median", 1500.0),
              "transcript": ("end of speech -> first audio median", 1500.0)}


def sine_sweep(seconds: float = SWEEP_S, rate: int = RATE) -> np.ndarray:
    """A linear sweep SWEEP_F0 -> SWEEP_F1 Hz, 10 ms fade in/out, as int16."""
    t = np.arange(int(seconds * rate)) / rate
    k = (SWEEP_F1 - SWEEP_F0) / seconds
    x = np.sin(2 * np.pi * (SWEEP_F0 * t + 0.5 * k * t * t)) * SWEEP_AMP
    fade = int(0.01 * rate)
    ramp = np.linspace(0, 1, fade)
    x[:fade] *= ramp
    x[-fade:] *= ramp[::-1]
    return (x * 32767).astype(np.int16)


def read_wav(path: str) -> np.ndarray:
    """A 16-bit WAV (any rate, mono or stereo) -> mono int16 at RATE (linear resampling: fine for a test signal)."""
    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: 16-bit PCM WAV only (got {8 * w.getsampwidth()}-bit)")
        rate, channels = w.getframerate(), w.getnchannels()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    data = data.astype(np.float64)
    if rate != RATE:
        n = int(len(data) * RATE / rate)
        data = np.interp(np.linspace(0, len(data) - 1, n), np.arange(len(data)), data)
    return np.clip(data, -32768, 32767).astype(np.int16)


def dbfs(x: np.ndarray) -> float:
    if not len(x):
        return -120.0
    rms = float(np.sqrt(np.mean(x.astype(np.float64) ** 2)))
    return 20 * np.log10(rms / 32768) if rms > 0 else -120.0


def summary(xs: List[float]) -> str:
    if not xs:
        return "no results"
    s = sorted(xs)
    p95 = s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))]
    return f"min {s[0]:.0f} | median {statistics.median(s):.0f} | p95 {p95:.0f} ms  (n={len(s)})"


class Sender:
    """Publishes a continuous stream: queued test audio, else silence, in 10 ms frames. Keeps SEND_LEAD_S queued on the
    source and lets its native side pace playout. The queue depth is OUR model (QueueModel), not
    rtc.AudioSource.queued_duration: in livekit rtc 1.2.1 that estimate never floors at 0, so after one stall it
    under-reports forever and a pacer that trusts it pushes a backlog that becomes permanent latency."""

    def __init__(self, source: rtc.AudioSource):
        self.source = source
        self.queue = QueueModel()
        self.pending: List[Tuple[np.ndarray, asyncio.Future, asyncio.Future]] = []
        self.task: Optional[asyncio.Task] = None
        self.stalls = 0   # times our model ran empty while sending (a hole in what was sent)

    def play(self, pcm: np.ndarray) -> Tuple[asyncio.Future, asyncio.Future]:
        """-> (first frame out at, last frame out at): perf_counter() + what was queued ahead of it."""
        loop = asyncio.get_running_loop()
        first, last = loop.create_future(), loop.create_future()
        pad = (-len(pcm)) % FRAME
        self.pending.append((np.concatenate([pcm, np.zeros(pad, np.int16)]), first, last))
        return first, last

    async def run(self) -> None:
        silence = np.zeros(FRAME, np.int16)
        cur: Optional[Tuple[np.ndarray, asyncio.Future, asyncio.Future]] = None
        pos = 0
        while True:
            if self.queue.depth() == 0.0 and self.queue.started:
                self.stalls += 1
            while self.queue.depth() < SEND_LEAD_S:
                if cur is None and self.pending:
                    cur, pos = self.pending.pop(0), 0
                if cur is not None:
                    chunk = cur[0][pos:pos + FRAME]
                    out_at = time.perf_counter() + self.queue.depth()   # when this frame starts playing
                    if pos == 0:
                        cur[1].set_result(out_at)
                    pos += FRAME
                    if pos >= len(cur[0]):
                        cur[2].set_result(out_at + FRAME / RATE)
                        cur = None
                else:
                    chunk = silence
                self.queue.add(FRAME / RATE)
                await self.source.capture_frame(rtc.AudioFrame(chunk.tobytes(), RATE, 1, FRAME))
            await asyncio.sleep(0.005)


class QueueModel:
    """Audio queued ahead of real-time playout: drains at real time, never below 0 (the native side plays silence
    when it is empty, so lost time is not owed back)."""

    def __init__(self):
        self.q, self.at, self.started = 0.0, time.perf_counter(), False

    def depth(self) -> float:
        now = time.perf_counter()
        self.q, self.at = max(0.0, self.q - (now - self.at)), now
        return self.q

    def add(self, seconds: float) -> None:
        self.depth()
        self.q += seconds
        self.started = True


class Receiver:
    """Every frame of the agent's track with its arrival time."""

    def __init__(self):
        self.frames: List[Tuple[float, np.ndarray]] = []
        self.task: Optional[asyncio.Task] = None
        self.rate: Optional[int] = None

    async def run(self, track: rtc.Track) -> None:
        stream = rtc.AudioStream(track, sample_rate=RATE, num_channels=1)
        async for event in stream:
            f = event.frame
            self.rate = f.sample_rate
            self.frames.append((time.perf_counter(), np.frombuffer(bytes(f.data), dtype=np.int16).copy()))

    def since(self, t0: float, t1: float) -> List[Tuple[float, np.ndarray]]:
        return [(t, x) for t, x in self.frames if t0 <= t <= t1]


def correlate(sent: np.ndarray, frames: List[Tuple[float, np.ndarray]], t_sent: float) -> Optional[Dict]:
    """Round trip and similarity of `sent` (first sample out at t_sent) inside the received frames."""
    if not frames:
        return None
    rec = np.concatenate([x for _, x in frames]).astype(np.float64)
    ref = sent.astype(np.float64)
    if len(rec) < len(ref):
        return None
    n = 1 << int(np.ceil(np.log2(len(rec) + len(ref))))
    xc = np.fft.irfft(np.fft.rfft(rec, n) * np.conj(np.fft.rfft(ref, n)), n)[:len(rec) - len(ref) + 1]
    k = int(np.argmax(xc))
    seg = rec[k:k + len(ref)]
    denom = float(np.linalg.norm(seg) * np.linalg.norm(ref))
    similarity = float(xc[k] / denom) if denom else 0.0
    # Sample k sits in frame f: that frame arrived at t_f, holding samples [start_f, start_f + len_f).
    start = 0
    for t_f, x in frames:
        if start + len(x) > k:
            sample_at = t_f - (start + len(x) - k) / RATE
            break
        start += len(x)
    else:
        return None
    return {"rtt_ms": (sample_at - t_sent) * 1000, "similarity": similarity,
            "gain_db": dbfs(seg.astype(np.int16)) - dbfs(sent)}


async def main() -> int:
    ap = argparse.ArgumentParser(description="Headless loopback harness for the echo agent.")
    ap.add_argument("-n", "--iterations", type=int, default=5)
    ap.add_argument("--wav", help="a real spoken WAV (required for fixed / transcript)")
    ap.add_argument("--expect", choices=("raw", "fixed", "transcript"), help="exit 1 if the agent runs another mode")
    args = ap.parse_args()
    dev_token.load_env()
    creds = dev_token.mint()
    print(f"room {creds['room']} as {creds['identity']}")

    room = rtc.Room()
    agent_mode: asyncio.Future = asyncio.get_running_loop().create_future()
    agent_track: asyncio.Future = asyncio.get_running_loop().create_future()
    receiver = Receiver()
    messages: List[Tuple[float, Dict]] = []

    @room.on("track_subscribed")
    def _on_track(track: rtc.Track, _pub, participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO and not agent_track.done():
            print(f"agent track from {participant.identity}")
            receiver.task = asyncio.ensure_future(receiver.run(track))
            agent_track.set_result(track)

    @room.on("data_received")
    def _on_data(packet: rtc.DataPacket):
        try:
            msg = json.loads(packet.data.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return
        messages.append((time.perf_counter(), msg))
        if msg.get("type") == "agent_mode" and not agent_mode.done():
            agent_mode.set_result(msg)
        elif msg.get("type") == "alive" and msg.get("echo") and not agent_mode.done():
            agent_mode.set_result({"echo": msg["echo"], "from": "heartbeat"})

    await room.connect(creds["url"], creds["token"])
    source = rtc.AudioSource(RATE, 1, queue_size_ms=200)
    track = rtc.LocalAudioTrack.create_audio_track("loopback-mic", source)
    opts = rtc.TrackPublishOptions()
    opts.source = rtc.TrackSource.SOURCE_MICROPHONE
    await room.local_participant.publish_track(track, opts)
    sender = Sender(source)
    sender.task = asyncio.ensure_future(sender.run())
    code = 0
    try:
        try:
            mode_msg = await asyncio.wait_for(agent_mode, AGENT_WAIT_S)
            await asyncio.wait_for(agent_track, AGENT_WAIT_S)
        except asyncio.TimeoutError:
            print(f"FAIL: no echo-mode agent within {AGENT_WAIT_S:.0f} s (is agent.py running with VOICE_ECHO_MODE=1?)")
            return 1
        mode = mode_msg["echo"]
        print(f"agent mode: {mode}  {json.dumps({k: v for k, v in mode_msg.items() if k != 'type'}, ensure_ascii=False)}")
        if args.expect and mode != args.expect:
            print(f"FAIL: expected {args.expect}, the agent runs {mode}")
            return 1
        await asyncio.sleep(1.0)   # let the stream settle
        if mode == "raw":
            sent = read_wav(args.wav) if args.wav else sine_sweep()
            label = args.wav or f"{SWEEP_S:.0f} s sweep {SWEEP_F0:.0f}->{SWEEP_F1:.0f} Hz"
            print(f"input: {label}")
            rtts, sims = [], []
            for i in range(1, args.iterations + 1):
                first, _last = sender.play(sent)
                t_sent = await first
                await asyncio.sleep(len(sent) / RATE + RAW_WINDOW_S)
                window = receiver.since(t_sent - 0.05, time.perf_counter())
                arrivals = [t for t, _ in window]
                worst = max((b - a for a, b in zip(arrivals, arrivals[1:])), default=0.0)
                got = f"{len(window)} frames received, longest gap {worst * 1000:.0f} ms"
                res = correlate(sent, window, t_sent)
                if res is None or res["similarity"] < 0.2:
                    print(f"  #{i}: nothing recognisable came back"
                          + (f" (best similarity {res['similarity']:.2f})" if res else "") + f" | {got}")
                    code = 1
                    continue
                rtts.append(res["rtt_ms"])
                sims.append(res["similarity"])
                print(f"  #{i}: round trip {res['rtt_ms']:.0f} ms | similarity {res['similarity']:.3f} | "
                      f"gain {res['gain_db']:+.1f} dB | {got}")
                await asyncio.sleep(0.5)
            print(f"round trip: {summary(rtts)}")
            if sims:
                print(f"similarity: min {min(sims):.3f} | median {statistics.median(sims):.3f}")
            results = rtts
        else:
            if not args.wav:
                print("FAIL: fixed / transcript mode needs --wav <spoken clip> (a sweep is not speech)")
                return 1
            clip = read_wav(args.wav)
            print(f"input: {args.wav} ({len(clip) / RATE:.2f} s)")
            results = []
            for i in range(1, args.iterations + 1):
                mark = len(messages)
                _first, last = sender.play(clip)
                t_end = await last
                deadline = t_end + REPLY_TIMEOUT_S
                first_audio, last_loud = None, None
                while time.perf_counter() < deadline:
                    await asyncio.sleep(0.05)
                    for t, x in receiver.since(t_end, time.perf_counter()):
                        if dbfs(x) > LOUD_DBFS:
                            first_audio = first_audio or t
                            last_loud = t
                    if last_loud and time.perf_counter() - last_loud > TAIL_QUIET_S:
                        break
                timing = next((m for _, m in messages[mark:] if m.get("type") == "echo_timing"), None)
                # The agent sends reply_audio just before its first audio frame: its arrival vs the first audio we hear
                # is the audio path's own delay (agent track -> LiveKit -> here), data-channel latency aside.
                started = next((t for t, m in messages[mark:] if m.get("type") == "reply_audio"), None)
                path = (f" | audio {1000 * (first_audio - started):.0f} ms after reply_audio"
                        if started and first_audio else "")
                heard = next((m for _, m in messages[mark:] if m.get("type") == "transcript"), None)
                text = ((heard or {}).get("results", {}).get("sarvam") or {}).get("text") if heard else None
                agent = (f" | agent: stt {timing.get('stt_ms')} ms, tts_first {timing.get('tts_first_ms')} ms, "
                         f"first_frame {timing.get('first_frame_ms')} ms, gaps {timing.get('gaps')}, "
                         f"{timing.get('outcome')}") if timing else " | agent: no echo_timing"
                if first_audio is None:
                    print(f"  #{i}: NO AUDIO back within {REPLY_TIMEOUT_S:.0f} s{agent}")
                    code = 1
                else:
                    ms = (first_audio - t_end) * 1000
                    results.append(ms)
                    print(f"  #{i}: end of input -> first audio {ms:.0f} ms{agent}{path}"
                          + (f" | heard: {text!r}" if text is not None else ""))
                await asyncio.sleep(GUARD_REST_S)
            print(f"end of input -> first audio: {summary(results)}")
        name, limit = THRESHOLDS[mode]
        if results:
            med = statistics.median(results)
            print(f"threshold {name} < {limit:.0f} ms: {'met' if med < limit else 'MISSED'} ({med:.0f} ms)")
        return code
    finally:
        sender.task.cancel()
        if receiver.task:
            receiver.task.cancel()
        await room.disconnect()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
