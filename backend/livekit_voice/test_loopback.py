"""E3: headless loopback harness for the echo agent. No browser, no human, no backend.

Joins a fresh room as a fake user (a dev_token.py token, which dispatches the agent), publishes known audio, records
what the agent sends back, and prints per-iteration numbers plus min / median / p95. The agent must already be running
with VOICE_ECHO_MODE=1; its ECHO_MODE is read from the agent's own "agent_mode" message (never assumed).

  raw         publishes a 3 s linear sine sweep (100 Hz -> 8 kHz; or --wav), cross-correlates sent vs received:
              round-trip latency (ms) and waveform similarity (normalized correlation peak, 1.0 = identical shape).
  fixed /     publishes --wav (a real spoken clip, required: a sweep is not speech, the VAD ignores it) followed by
  transcript  silence; measures end of input -> first returned agent audio (ms). Also prints the agent's own
              echo_timing numbers (stt / tts_first / first_frame / gaps) and, in transcript mode, what it heard.

Sending starts only when both directions are CONFIRMED (no fixed sleep): the agent subscribed to our mic
(local_track_subscribed), we subscribed to its track, and in raw mode the agent's raw_stats report our frames arriving.
Raw mode prints, per iteration: frames we sent; the agent's frames in / pushed to its AudioSource / loud, its longest
capture_frame wait and the SDK's queued_duration; both sides' NetEq counters (loss, concealment, time-stretch, jitter
buffer delay; rtc_stats.py); and the sweep matched in SEGMENTS slices (a delay that moves inside one sweep is the
jitter buffer adapting). A failed iteration also gets a "cause:" line built from those counters.

What is measured: this process -> LiveKit -> agent -> LiveKit -> this process, network and server included. NOT the
browser's capture / playout or the sound device: a browser on wired headphones adds those on top.

    .venv/Scripts/python test_loopback.py                          # raw mode agent, 5 sweeps
    .venv/Scripts/python test_loopback.py -n 10 --wav clip.wav     # fixed / transcript agent, 10 utterances
    .venv/Scripts/python test_loopback.py --expect raw             # exit 1 if the agent runs another mode
    .venv/Scripts/python test_loopback.py --probe                  # the network alone: no audio, no agent

--probe joins a room with no agent and no audio and reports the network path only: the selected ICE candidate pair
(host / srflx / prflx / relay; a TURN relay is named with its url), its STUN round-trip times sampled every second,
the LiveKit Cloud regions ranked for this machine (/settings/regions) and which of them the SFU's media address
belongs to (DNS match, reverse DNS), plus an ICMP ping to that address as a cross-check.

Exit code 1 when an iteration got nothing back, or the agent never said its mode. Thresholds from the brief are
printed (met / MISSED) but never change the exit code: the numbers are what matter, not passing.
Needs only LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET (shell or backend/.env) and the agent venv (numpy).
"""
import argparse
import asyncio
import ipaddress
import json
import socket
import subprocess
import urllib.request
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
import rtc_stats  # noqa: E402

INBOUND_COUNTERS = ("packets_received", "packets_lost", "concealed_samples", "silent_concealed_samples",
                    "concealment_events", "inserted_for_deceleration", "removed_for_acceleration",
                    "jitter_buffer_delay_s", "jitter_buffer_emitted", "total_samples_received")


def inbound_delta(before: Optional[Dict], after: Optional[Dict]) -> Optional[Dict]:
    """after - before for rtc_stats.inbound_audio's counters, plus the average jitter-buffer delay over the interval (ms)."""
    if not after:
        return None
    b = before or {k: 0 for k in INBOUND_COUNTERS}
    d = {k: after[k] - b.get(k, 0) for k in INBOUND_COUNTERS}
    d["jitter_buffer_ms"] = (1000 * d["jitter_buffer_delay_s"] / d["jitter_buffer_emitted"]
                             if d["jitter_buffer_emitted"] else None)
    d["jitter_ms"] = after["jitter_ms"]
    return d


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
SEGMENTS = 10                # raw diagnosis: the sweep is also matched in this many slices, each on its own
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
        self.frames = 0   # every frame handed to capture_frame (test audio and silence)
        self.item_frames: List[int] = []   # frames of each finished play() item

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
                        self.item_frames.append(pos // FRAME)
                        cur = None
                else:
                    chunk = silence
                self.queue.add(FRAME / RATE)
                await self.source.capture_frame(rtc.AudioFrame(chunk.tobytes(), RATE, 1, FRAME))
                self.frames += 1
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


def segment_lags(sent: np.ndarray, frames: List[Tuple[float, np.ndarray]], t_sent: float) -> List[Tuple[float, float]]:
    """The sweep cut into SEGMENTS slices, each matched on its own in the received audio -> [(round trip ms of that
    slice, its similarity)]. A clean loopback gives the same round trip for every slice; a jitter buffer that
    stretches or squeezes audio mid-sweep (NetEq) shows as round trips that drift from slice to slice, and that kills
    the whole-sweep match even when every frame arrived."""
    if not frames:
        return []
    out = []
    n = len(sent) // SEGMENTS
    for k in range(SEGMENTS):
        seg = sent[k * n:(k + 1) * n]
        res = correlate(seg, frames, t_sent + k * n / RATE)
        out.append((res["rtt_ms"], res["similarity"]) if res else (float("nan"), 0.0))
    return out


def failure_cause(sweep_frames: int, agent: List[Dict], loud_back: int, ours: Optional[Dict],
                  seg_rtts: List[float]) -> str:
    """What the evidence says about a raw iteration that did not match: which leg lost the sweep, or how it was
    distorted. Facts only, from the counters printed above it."""
    if len(agent) >= 2:
        a0, a1 = agent[0], agent[-1]
        loud_in = a1["loud_in"] - a0["loud_in"]
        ad = inbound_delta(a0.get("inbound"), a1.get("inbound")) or {}
        if loud_in < sweep_frames // 2:
            return (f"the sweep did not reach the agent (harness -> agent leg: {loud_in} of {sweep_frames} sweep frames "
                    f"arrived loud; agent inbound lost {ad.get('packets_lost', '?')}, concealment events "
                    f"{ad.get('concealment_events', '?')})")
    if loud_back < sweep_frames // 2:
        return f"the agent's echo did not reach us (agent -> harness leg: {loud_back} loud frames back)"
    parts = []
    if ours and (ours["packets_lost"] or ours["concealment_events"]):
        parts.append(f"loss/concealment on agent -> harness ({ours['packets_lost']} lost, "
                     f"{ours['concealment_events']} events)")
    if len(agent) >= 2:
        ad = inbound_delta(agent[0].get("inbound"), agent[-1].get("inbound")) or {}
        if ad.get("packets_lost") or ad.get("concealment_events"):
            parts.append(f"loss/concealment on harness -> agent ({ad['packets_lost']} lost, "
                         f"{ad['concealment_events']} events)")
    if seg_rtts and max(seg_rtts) - min(seg_rtts) > 50:
        parts.append(f"the delay moved {max(seg_rtts) - min(seg_rtts):.0f} ms inside the sweep (jitter buffer)")
    return ("audio arrived but distorted: " + "; ".join(parts)) if parts else \
        "audio arrived, no loss, concealment or delay change counted: unexplained (check the slices)"


def fmt_inbound(d: Optional[Dict]) -> str:
    if not d:
        return "no inbound stats"
    jb = f"{d['jitter_buffer_ms']:.0f}" if d.get("jitter_buffer_ms") is not None else "-"
    return (f"lost {d['packets_lost']} / rcvd {d['packets_received']}, concealed {d['concealed_samples']} "
            f"({d['concealment_events']} events), stretched +{d['inserted_for_deceleration']} "
            f"squeezed -{d['removed_for_acceleration']} samples, jitter buffer {jb} ms")


PROBE_S = 20.0


def _is_private(addr: str) -> bool:
    try:
        return ipaddress.ip_address(addr).is_private
    except ValueError:
        return False


def _cand(c: Dict) -> str:
    """A candidate for printing: type and protocol; our own addresses are never printed, only public / private."""
    where = "private address" if _is_private(c.get("address", "")) else "public address"
    relay = f", TURN {c['url']} over {c['relay_protocol']}" if c.get("type") == "relay" else ""
    return f"{c.get('type')} / {c.get('protocol')} ({where}{relay})"


def _regions(url: str, token: str) -> List[Dict]:
    base = url.replace("wss://", "https://").replace("ws://", "http://").rstrip("/")
    req = urllib.request.Request(base + "/settings/regions", headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read()).get("regions", [])


def _ping_ms(addr: str, count: int = 10) -> str:
    """ICMP round trip to addr with the OS ping (Windows or POSIX flags). A blocked ping is reported, not guessed."""
    flag = "-n" if sys.platform.startswith("win") else "-c"
    out = subprocess.run(["ping", flag, str(count), addr], capture_output=True, text=True, timeout=60).stdout
    times = [float(x) for x in __import__("re").findall(r"time[=<]([0-9.]+) ?ms", out)]
    if not times:
        return f"no ICMP replies ({count} sent; the SFU may drop ping)"
    return (f"min {min(times):.0f} | median {statistics.median(times):.0f} | max {max(times):.0f} ms "
            f"({len(times)}/{count} replies)")


async def probe(seconds: float) -> int:
    """The network path to LiveKit alone (see the module doc). Exit 1 if no candidate pair was selected."""
    creds = dev_token.mint(dispatch_agent=False)
    print(f"probe: room {creds['room']}, no agent, no audio, {seconds:.0f} s of samples")
    room = rtc.Room()
    t = time.perf_counter()
    await room.connect(creds["url"], creds["token"])
    print(f"connect (signal + ICE + DTLS): {(time.perf_counter() - t) * 1000:.0f} ms")
    samples: Dict[str, List[float]] = {}
    last: Dict[str, Dict] = {}
    try:
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            await asyncio.sleep(1.0)
            st = await room.get_rtc_stats()
            for side in ("publisher", "subscriber"):
                pair = rtc_stats.selected_pair(getattr(st, f"{side}_stats"))
                if pair is None:
                    continue
                last[side] = pair
                if pair["current_rtt_ms"] > 0:
                    samples.setdefault(side, []).append(pair["current_rtt_ms"])
    finally:
        await room.disconnect()
    if not last:
        print("FAIL: no selected ICE candidate pair in the stats")
        return 1
    remote_ips = set()
    for side, pair in last.items():
        rtts = samples.get(side, [])
        rtt = (f"min {min(rtts):.0f} | median {statistics.median(rtts):.0f} | max {max(rtts):.0f} ms "
               f"({len(rtts)} samples)") if rtts else "no RTT samples"
        avg = f"{pair['avg_rtt_ms']:.0f} ms over {pair['stun_responses']} STUN checks" if pair["avg_rtt_ms"] else "-"
        print(f"{side} peer connection ({pair['ice_state']}, pair {pair['state']}, "
              f"{pair['pair_changes']} pair change(s)):")
        print(f"  local  {_cand(pair['local'])}")
        print(f"  remote {_cand(pair['remote'])} [{pair['remote'].get('address')}]:{pair['remote'].get('port')}")
        print(f"  ICE round trip (current, sampled 1/s): {rtt}; running average {avg}")
        print(f"  relayed through TURN: {'YES' if 'relay' in (pair['local']['type'], pair['remote']['type']) else 'no'}")
        if pair["remote"].get("address"):
            remote_ips.add(pair["remote"]["address"])
    regions = _regions(creds["url"], creds["token"])
    print("LiveKit Cloud regions ranked for this machine (/settings/regions, distance from here):")
    resolved: Dict[str, set] = {}
    for r in regions:
        host = r["url"].split("://", 1)[-1].split("/")[0]
        try:
            resolved[r["region"]] = {a[4][0] for a in socket.getaddrinfo(host, 443)}
        except socket.gaierror as err:
            resolved[r["region"]] = set()
            print(f"  ({host}: DNS failed: {err})")
        print(f"  {r['region']:<14} {int(r.get('distance', 0)) / 1000:>7.0f} km")
    for r in regions[:3]:   # ICMP to each nearest region's signal host: which one the SFU's ping matches
        host = r["url"].split("://", 1)[-1].split("/")[0]
        print(f"  ping {r['region']:<14} {_ping_ms(host, 5)}")
    for ip in sorted(remote_ips):
        same = [name for name, ips in resolved.items() if ip in ips]

        def shared_bits(a: str, b: str) -> int:   # leading bits two addresses have in common (same family only)
            x, y = ipaddress.ip_address(a), ipaddress.ip_address(b)
            if x.version != y.version:
                return -1
            width = 32 if x.version == 4 else 128
            return width - (int(x) ^ int(y)).bit_length()

        closeness = sorted(((max((shared_bits(ip, a) for a in ips), default=-1), name) for name, ips in resolved.items()),
                           reverse=True)
        print(f"  shared address prefix with each region's DNS: "
              + ", ".join(f"{name} /{bits}" for bits, name in closeness if bits >= 0))
        tied = len(closeness) > 1 and closeness[0][0] == closeness[1][0]
        net = [closeness[0][1]] if closeness and closeness[0][0] > 0 and not tied else []
        try:
            rdns = socket.gethostbyaddr(ip)[0]
        except (socket.herror, socket.gaierror):
            rdns = "none"
        verdict = (f"region {same[0]} (DNS match)" if same else f"region {net[0]} (longest shared address prefix with its DNS: likely, not proof)" if net
                   else "not determinable from DNS")
        print(f"SFU media address {ip}: {verdict}; reverse DNS {rdns}")
        print(f"  ICMP ping: {_ping_ms(ip)}")
    return 0


async def main() -> int:
    ap = argparse.ArgumentParser(description="Headless loopback harness for the echo agent.")
    ap.add_argument("-n", "--iterations", type=int, default=5)
    ap.add_argument("--wav", help="a real spoken WAV (required for fixed / transcript)")
    ap.add_argument("--expect", choices=("raw", "fixed", "transcript"), help="exit 1 if the agent runs another mode")
    ap.add_argument("--probe", action="store_true", help="the network path only: ICE pair, RTT, SFU region; no audio")
    ap.add_argument("--probe-seconds", type=float, default=PROBE_S)
    args = ap.parse_args()
    dev_token.load_env()
    if args.probe:
        return await probe(args.probe_seconds)
    creds = dev_token.mint()
    print(f"room {creds['room']} as {creds['identity']}")

    room = rtc.Room()
    agent_mode: asyncio.Future = asyncio.get_running_loop().create_future()
    agent_track: asyncio.Future = asyncio.get_running_loop().create_future()
    receiver = Receiver()
    messages: List[Tuple[float, Dict]] = []
    t0 = time.perf_counter()
    timeline: List[Tuple[float, str]] = []
    mic_subscribed: asyncio.Future = asyncio.get_running_loop().create_future()
    agent_hearing: asyncio.Future = asyncio.get_running_loop().create_future()   # raw: the agent reports frames in

    def mark(what: str) -> None:
        timeline.append((time.perf_counter(), what))

    @room.on("local_track_subscribed")
    def _on_local_sub(_track):
        mark("agent subscribed to our mic (local_track_subscribed)")
        if not mic_subscribed.done():
            mic_subscribed.set_result(time.perf_counter())

    @room.on("track_subscribed")
    def _on_track(track: rtc.Track, _pub, participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO and not agent_track.done():
            print(f"agent track from {participant.identity}")
            mark("we subscribed to the agent's track (track_subscribed)")
            receiver.task = asyncio.ensure_future(receiver.run(track))
            agent_track.set_result(track)

    @room.on("data_received")
    def _on_data(packet: rtc.DataPacket):
        try:
            msg = json.loads(packet.data.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return
        messages.append((time.perf_counter(), msg))
        if msg.get("type") == "raw_stats" and msg.get("frames_in") and not any("agent receiving" in w for _, w in timeline):
            mark(f"agent receiving our mic (raw_stats #{msg.get('seq')}: {msg['frames_in']} frames in)")
            if not agent_hearing.done():
                agent_hearing.set_result(time.perf_counter())
        if msg.get("type") == "agent_mode" and not agent_mode.done():
            mark("agent_mode received")
            agent_mode.set_result(msg)
        elif msg.get("type") == "alive" and msg.get("echo") and not agent_mode.done():
            agent_mode.set_result({"echo": msg["echo"], "from": "heartbeat"})

    await room.connect(creds["url"], creds["token"])
    mark("connected")
    source = rtc.AudioSource(RATE, 1, queue_size_ms=200)
    track = rtc.LocalAudioTrack.create_audio_track("loopback-mic", source)
    opts = rtc.TrackPublishOptions()
    opts.source = rtc.TrackSource.SOURCE_MICROPHONE
    await room.local_participant.publish_track(track, opts)
    mark("our mic published")
    sender = Sender(source)
    sender.task = asyncio.ensure_future(sender.run())
    mark("sender started (silence)")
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
        # Start only once both directions are CONFIRMED, never after a fixed sleep: the agent has subscribed to our
        # mic (local_track_subscribed), we have its track (above), and in raw mode the agent's own raw_stats say our
        # frames are arriving. agent_mode can come before the agent's subscription, so it proves nothing on its own.
        try:
            await asyncio.wait_for(asyncio.shield(mic_subscribed), AGENT_WAIT_S)
            if mode == "raw":
                await asyncio.wait_for(asyncio.shield(agent_hearing), AGENT_WAIT_S)
        except asyncio.TimeoutError:
            print(f"FAIL: the agent did not {'subscribe to' if not mic_subscribed.done() else 'report frames from'} "
                  f"our mic within {AGENT_WAIT_S:.0f} s")
            return 1
        mark("both directions confirmed: sending starts")
        if mode == "raw":
            sent = read_wav(args.wav) if args.wav else sine_sweep()
            label = args.wav or f"{SWEEP_S:.0f} s sweep {SWEEP_F0:.0f}->{SWEEP_F1:.0f} Hz"
            print(f"input: {label}")
            print("timeline (s from connect start):")
            for t, what in timeline:
                print(f"  {t - t0:7.3f}  {what}")
            if not mic_subscribed.done():
                print("  (the agent has NOT subscribed to our mic yet)")
            rtts, sims = [], []
            failures = 0
            for i in range(1, args.iterations + 1):
                mark_msgs = len(messages)
                ours_before = rtc_stats.inbound_audio(rtc_stats.reports(await room.get_rtc_stats()))
                stalls_before, frames_before = sender.stalls, sender.frames
                sdk_q_before = source.queued_duration
                first, _last = sender.play(sent)
                t_sent = await first
                await asyncio.sleep(len(sent) / RATE + RAW_WINDOW_S)
                ours = inbound_delta(ours_before,
                                               rtc_stats.inbound_audio(rtc_stats.reports(await room.get_rtc_stats())))
                window = receiver.since(t_sent - 0.05, time.perf_counter())
                arrivals = [t for t, _ in window]
                worst = max((b - a for a, b in zip(arrivals, arrivals[1:])), default=0.0)
                loud = sum(1 for _, x in window if dbfs(x) > LOUD_DBFS)
                got = (f"{len(window)} frames received ({loud} loud; {len(sent) // FRAME} sweep frames sent), "
                       f"longest gap {worst * 1000:.0f} ms")
                agent = [m for _, m in messages[mark_msgs:] if m.get("type") == "raw_stats"]
                if len(agent) >= 2:
                    a0, a1 = agent[0], agent[-1]
                    ad = inbound_delta(a0.get("inbound"), a1.get("inbound"))
                    agent_line = (f"agent: {a1['frames_in'] - a0['frames_in']} in / {a1['frames_out'] - a0['frames_out']}"
                                  f" pushed / {a1['loud_in'] - a0['loud_in']} loud in, capture wait max "
                                  f"{max(m['capture_wait_max_ms'] for m in agent):.0f} ms, sdk queued "
                                  f"{min(m['sdk_queued_ms'] for m in agent):.0f}..{max(m['sdk_queued_ms'] for m in agent):.0f}"
                                  f" ms | agent inbound: {fmt_inbound(ad)}")
                else:
                    agent_line = f"agent: {len(agent)} raw_stats messages in this iteration (an older agent?)"
                segs = segment_lags(sent, window, t_sent)
                seg_rtts = [r for r, _ in segs if r == r]
                seg_line = ("slices: rtt " + " ".join(f"{r:.0f}" if r == r else "-" for r, _ in segs)
                            + f" ms | spread {max(seg_rtts) - min(seg_rtts):.0f} ms" if seg_rtts else "slices: none")
                seg_line += " | sim " + " ".join(f"{x:.2f}" for _, x in segs)
                res = correlate(sent, window, t_sent)
                diag = (f"      sent {sender.frames - frames_before} frames, {sender.stalls - stalls_before} sender stalls, "
                        f"our sdk queued {sdk_q_before * 1000:.0f}->{source.queued_duration * 1000:.0f} ms (model "
                        f"{sender.queue.depth() * 1000:.0f} ms)\n      {agent_line}\n      ours inbound: "
                        f"{fmt_inbound(ours)}\n      {seg_line}")
                if res is None or res["similarity"] < 0.2:
                    print(f"  #{i}: nothing recognisable came back"
                          + (f" (best similarity {res['similarity']:.2f})" if res else "") + f" | {got}\n{diag}"
                          + f"\n      cause: {failure_cause(len(sent) // FRAME, agent, loud, ours, seg_rtts)}")
                    code = 1
                    failures += 1
                    continue
                rtts.append(res["rtt_ms"])
                sims.append(res["similarity"])
                print(f"  #{i}: round trip {res['rtt_ms']:.0f} ms | similarity {res['similarity']:.3f} | "
                      f"gain {res['gain_db']:+.1f} dB | {got}\n{diag}")
                await asyncio.sleep(0.5)
            print(f"failures: {failures} of {args.iterations}")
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
