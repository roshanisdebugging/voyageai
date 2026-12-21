"""Stage 1 measurement: Sarvam's REST speech-to-text against Sarvam Realtime (WebSocket), back to back in one run.

A measurement only: the agent does not use this file, and nothing here changes the voice path.

Every clip goes each way (--arms), one right after the other, in an order that rotates, so all see the same network:
  rest    stt_compare.sarvam_stt(pcm), the agent's own function on its kept-alive session, called at the marker
  ws      one Realtime socket kept open for the round: the clip in 100 ms chunks at real-time pace, then the marker
  ws_new  a new Realtime socket per utterance, opened when the agent's VAD would report speech (SPEECH_SEEN_S into
          the clip), the audio held until it is open: what "open on speech start" costs
  rest_opus  the REST call again with the clip as OGG Opus (about a tenth of the WAV). Diagnostic: how much of
          REST's time is uploading the WAV after the turn ended
Same model, mode, language detection and keyterms for all (from stt_compare). Realtime: endpointing=manual.
A round is one agent session: a new REST connection, warmed as the agent warms it, a new socket, the clips shuffled.
(TCP's send window starts small on a new connection, so a session's first WAV uploads cost extra round trips.)

The marker is the moment the agent's VAD ends the turn. The clips are the agent's own recordings (0.5 s prefix, the
speech, the 0.8 s silence that ends a turn), so a clip's last sample IS that moment. Every time is marker ->
transcript in hand. A ping goes out on the round's open socket right before speech_end, and right before each REST
call, so a ws, rest or rest_opus sample splits into network (marker -> pong) and the path's own time (pong -> answer).

Bias checks: every real TCP + TLS connect of the REST path is counted (requests' own pool counter misses a dropped
connection that is reopened in place), and so is sarvam_stt's quiet second attempt. A timed REST call that needed
either is VOID: listed, left out of the numbers. This process's own event-loop stalls are recorded too.

    .venv/Scripts/python stt_stream_probe.py --label home-wifi              # rest and ws, 3 rounds, about 1 min each
    .venv/Scripts/python stt_stream_probe.py --label hotspot --arms rest,ws,ws_new --rounds 1
    .venv/Scripts/python stt_stream_probe.py --report a.jsonl b.jsonl       # the tables again, per label (--pool: as one)
    .venv/Scripts/python stt_stream_probe.py --keepalive                    # how long an idle REST connection lives

--clips: a text file, one clip per line: "<wav, relative to the file> <tag>" (tag: one-word, short, mixed, ...).
Results hold the words heard: they go to recordings/stage1/ (gitignored). 34 s of clips cost about Rs 0.55 a round for
rest and ws (Rs 0.49 per minute of audio, both paths).
Exit code 1 if any sample failed. A failed sample is recorded as failed; nothing is retried.
Needs SARVAM_API_KEY, and for the SFU round trip the three LIVEKIT_* variables (shell or backend/.env).
"""
import argparse
import asyncio
import collections
import ctypes
import io
import itertools
import json
import os
import random
import re
import statistics
import sys
import threading
import time
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import aiohttp
import requests
import urllib3.connection
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
load_dotenv(HERE.parent / ".env")
import stt_compare  # noqa: E402

REALTIME_URL = "wss://api.sarvam.ai/speech-to-text-realtime/ws"
BYTES_PER_S = 32000          # 16 kHz mono int16
CHUNK = 3200                 # 100 ms
SPEECH_SEEN_S = 0.55         # agent.PREFIX_PADDING_S 0.5 + silero's min_speech_duration 0.05: START_OF_SPEECH arrives
WAIT_S = stt_compare.TIMEOUT_S
REST_BETWEEN_S = 0.3
STALL_MS = 50.0              # our own event loop late by more than this inside a timed window: flagged
ARMS = ("rest", "ws", "ws_new", "rest_opus")
OPUS_BIT_RATE = 24_000
TARGET_MS, DEAD_MS = (150, 250), 400     # the brief's bar for the final after end of speech
KEEPALIVE_GAPS_S = (5, 15, 30, 45, 55, 58, 62, 65)
LINE = (("under 150", 0, 150), ("150-500", 150, 500), ("over 500", 500, 1e9))    # SFU round trip, ms


def steady() -> None:
    """Windows: this process (only this one) opts out of power throttling and takes 1 ms timers and high priority, so a
    laptop on battery adds less of its own lateness to the numbers (measured: worst 2.5 ms instead of 36). A refused
    call raises."""
    if sys.platform != "win32":
        return

    class Throttling(ctypes.Structure):
        _fields_ = [("Version", ctypes.c_ulong), ("ControlMask", ctypes.c_ulong), ("StateMask", ctypes.c_ulong)]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    me, off = ctypes.c_void_p(k.GetCurrentProcess()), Throttling(1, 0x1 | 0x4, 0)   # execution speed, timer resolution
    if not k.SetProcessInformation(me, 4, ctypes.byref(off), ctypes.sizeof(off)) or not k.SetPriorityClass(me, 0x80):
        raise ctypes.WinError(ctypes.get_last_error())
    ctypes.WinDLL("winmm").timeBeginPeriod(1)


# ---- what the REST path really does on the wire -----------------------------------------------------------------
class Wire:
    """Counts urllib3's real connects and requests' sends in this process, per thread, with their durations."""

    def __init__(self) -> None:
        self.connects: List[Tuple[int, float]] = []    # (thread id, ms)
        self.sends: List[int] = []
        connect, send = urllib3.connection.HTTPSConnection.connect, HTTPAdapter.send

        def counted_connect(conn):
            t = time.perf_counter()
            try:
                return connect(conn)
            finally:
                self.connects.append((threading.get_ident(), (time.perf_counter() - t) * 1000))

        def counted_send(adapter, *args, **kwargs):
            self.sends.append(threading.get_ident())
            return send(adapter, *args, **kwargs)

        urllib3.connection.HTTPSConnection.connect = counted_connect
        HTTPAdapter.send = counted_send


class LoopLag:
    """How late this process's own event loop runs."""

    def __init__(self) -> None:
        self.late: List[Tuple[float, float]] = []

    async def run(self) -> None:
        while True:
            t = time.perf_counter()
            await asyncio.sleep(0.02)
            self.late.append((time.perf_counter(), (time.perf_counter() - t - 0.02) * 1000))

    def worst(self, a: float, b: float) -> float:
        return max((ms for t, ms in self.late if a <= t <= b + 0.05), default=0.0)


class SfuRtt:
    """The LiveKit media server's ICE round trip, sampled once a second for the whole run (no audio, no agent)."""

    def __init__(self) -> None:
        self.samples: List[Tuple[float, float]] = []
        self.note = "not measured"

    async def run(self) -> None:
        import dev_token        # imported by main() already: loading them here would stall the loop for over a second
        import rtc_stats
        from livekit import rtc
        room = rtc.Room()
        creds = dev_token.mint(dispatch_agent=False)
        try:
            t = time.perf_counter()
            await room.connect(creds["url"], creds["token"])
            self.note = f"connected in {(time.perf_counter() - t) * 1000:.0f} ms"
            while True:
                await asyncio.sleep(1.0)
                pair = rtc_stats.selected_pair(rtc_stats.reports(await room.get_rtc_stats()))
                if pair and pair["current_rtt_ms"] > 0:
                    self.samples.append((time.perf_counter(), pair["current_rtt_ms"]))
        except asyncio.CancelledError:
            raise
        except Exception as err:
            self.note = f"FAILED: {type(err).__name__}: {str(err)[:160]}"
            print(f"SFU round trip {self.note}", flush=True)
        finally:
            await room.disconnect()

    def at(self, t: float) -> Optional[float]:
        near = [(abs(s - t), ms) for s, ms in self.samples if abs(s - t) < 10]
        return round(min(near)[1], 1) if near else None


# ---- one Realtime connection --------------------------------------------------------------------------------------
class Realtime:
    def __init__(self, http: aiohttp.ClientSession, stream_type: str, mode: str) -> None:
        self.http = http
        self.query = {"language_code": "auto", "model": stt_compare.SARVAM_MODEL, "stream_type": stream_type,
                      "mode": mode, "endpointing": "manual", "encoding": "linear16", "sample_rate": "16000",
                      "keyterms": json.dumps(stt_compare.SARVAM_KEYTERMS)}
        self.opened = asyncio.Event()
        self.connect_ms: Optional[float] = None
        self.dead: Optional[str] = None
        self.partials: List[Tuple[float, Dict]] = []
        self.waiting: Dict[str, asyncio.Future] = {}

    async def open(self) -> None:
        t = time.perf_counter()
        try:
            self.ws = await asyncio.wait_for(self.http.ws_connect(
                REALTIME_URL, params=self.query, headers={"api-subscription-key": os.environ["SARVAM_API_KEY"].strip()}),
                WAIT_S)
        except Exception as err:
            self._fail(f"connect: {type(err).__name__} {str(err)[:120]}")
            raise
        self.connect_ms = (time.perf_counter() - t) * 1000
        self.reader = asyncio.create_task(self._read())
        self.opened.set()

    def _fail(self, why: str) -> None:
        self.dead = self.dead or why
        for f in self.waiting.values():
            if not f.done():
                f.set_exception(RuntimeError(why))

    async def _read(self) -> None:
        async for m in self.ws:
            now = time.perf_counter()
            if m.type != aiohttp.WSMsgType.TEXT:
                continue
            d = json.loads(m.data)
            kind = d.get("event")
            if kind == "transcript.partial":
                self.partials.append((now, d))
            elif kind == "error":
                self._fail(f"server error {d.get('code')}: {str(d.get('message'))[:120]}")
            elif kind in self.waiting and not self.waiting[kind].done():
                self.waiting[kind].set_result((now, d))
        self._fail(f"socket closed (code {self.ws.close_code})")

    def expect(self, *kinds: str) -> None:
        self.waiting = {k: asyncio.get_running_loop().create_future() for k in kinds}
        for f in self.waiting.values():     # a future failed by a dead socket that nobody awaits is not a second error
            f.add_done_callback(lambda x: x.cancelled() or x.exception())
        if self.dead:
            self._fail(self.dead)

    async def got(self, kind: str) -> Tuple[float, Dict]:
        return await asyncio.wait_for(asyncio.shield(self.waiting[kind]), WAIT_S)

    async def end(self) -> Optional[float]:
        """-> the seconds of audio Sarvam bills for this connection (session.end), then close."""
        if self.dead or not self.opened.is_set():
            return None
        self.expect("session.end")
        await self.ws.send_str('{"event": "end"}')
        _, d = await self.got("session.end")
        await self.ws.close()
        await self.reader
        return float(d.get("audio_duration_s") or 0)


async def sleep_until(t: float) -> None:
    await asyncio.sleep(max(0.0, t - time.perf_counter()))


async def through_socket(rt: Realtime, pcm: bytes, open_at_s: Optional[float]) -> Dict:
    """One utterance. open_at_s: open the connection that far into the clip (ws_new); None = already open (ws)."""
    rt.partials = []
    rt.expect("pong", "transcript.final")
    queue: asyncio.Queue = asyncio.Queue()
    t0 = time.perf_counter()

    async def connect() -> None:
        await sleep_until(t0 + open_at_s)
        await rt.open()

    async def send() -> None:
        await rt.opened.wait()
        await rt.ws.send_str('{"event": "speech_start"}')
        while (chunk := await queue.get()) is not None:
            await rt.ws.send_bytes(chunk)
        await rt.ws.send_str('{"event": "ping"}')
        await rt.ws.send_str('{"event": "speech_end"}')

    connecting = asyncio.create_task(connect()) if open_at_s is not None else None
    sending = asyncio.create_task(send())
    try:
        for i in range(0, len(pcm), CHUNK):
            chunk = pcm[i:i + CHUNK]
            await sleep_until(t0 + (i + len(chunk)) / BYTES_PER_S)     # a chunk exists only once it was spoken
            queue.put_nowait(chunk)
        marker = time.perf_counter()
        queue.put_nowait(None)
        if connecting is not None:
            await connecting            # a failed connect raises here
        t_pong, _ = await rt.got("pong")
        t_final, final = await rt.got("transcript.final")
    finally:
        tasks = [t for t in (sending, connecting) if t is not None]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    start = float(final.get("speech_start_s") or 0.0)
    partials = [[round(t - t0, 3), round(float(d["speech_end_s"]) - start, 3) if d.get("speech_end_s") is not None else None,
                 d.get("text") or ""] for t, d in rt.partials]
    out = {"marker": marker, "done": t_final, "ms": (t_final - marker) * 1000, "pong_ms": (t_pong - marker) * 1000,
           "text": (final.get("text") or "").strip(), "language": final.get("language"), "partials": partials,
           "marker_s": round(marker - t0, 3)}
    if open_at_s is not None:
        out["connect_ms"] = rt.connect_ms
        out["open_after_marker_ms"] = (t0 + open_at_s + rt.connect_ms / 1000 - marker) * 1000
    return out


def to_opus(pcm: bytes) -> bytes:
    import av
    import numpy as np
    box = io.BytesIO()
    with av.open(box, "w", format="ogg") as out:
        track = out.add_stream("libopus", rate=16000, layout="mono")
        track.bit_rate = OPUS_BIT_RATE
        frame = av.AudioFrame.from_ndarray(np.frombuffer(pcm, np.int16).reshape(1, -1), format="s16", layout="mono")
        frame.sample_rate = 16000
        for packet in [*track.encode(frame), *track.encode(None)]:
            out.mux(packet)
    return box.getvalue()


def rest_opus(pcm: bytes) -> Dict:
    """stt_compare.sarvam_stt's request on the same session, with an Opus file instead of the WAV. Encoding is part of
    the time. No second attempt."""
    data = to_opus(pcm)
    res = stt_compare._session().post(
        stt_compare.SARVAM_STT_URL, headers={"api-subscription-key": os.environ["SARVAM_API_KEY"].strip()},
        files={"file": ("speech.ogg", data, "audio/ogg")},
        data={"model": stt_compare.SARVAM_MODEL, "mode": stt_compare.SARVAM_MODE,
              "language_code": stt_compare.SARVAM_LANGUAGE, "keyterms": json.dumps(stt_compare.SARVAM_KEYTERMS)},
        timeout=WAIT_S)
    if res.status_code != 200:
        raise RuntimeError(f"HTTP {res.status_code} {str((res.json().get('error') or {}).get('code'))[:60]}")
    body = res.json()
    return {"text": (body.get("transcript") or "").strip(), "language": body.get("language_code"),
            "bytes": len(data)}


async def through_rest(pcm: bytes, wire: Wire, rt: Realtime, call=stt_compare.sarvam_stt) -> Dict:
    """rt: the round's open socket, only for the ping that tells this call's network share."""
    connects, sends = len(wire.connects), len(wire.sends)
    ping = rt.opened.is_set() and not rt.dead
    if ping:
        rt.expect("pong")
    marker = time.perf_counter()
    if ping:
        await rt.ws.send_str('{"event": "ping"}')
    r = await asyncio.to_thread(call, pcm)
    done = time.perf_counter()
    out = {"marker": marker, "done": done, "ms": (done - marker) * 1000, "text": r["text"], "language": r["language"],
           "handshakes": len(wire.connects) - connects, "sends": len(wire.sends) - sends,
           "bytes": r.get("bytes", len(pcm) + 44)}
    if ping:
        out["pong_ms"] = ((await rt.got("pong"))[0] - marker) * 1000
    return out


# ---- the run ------------------------------------------------------------------------------------------------------
def read_clips(path: Path) -> List[Dict]:
    clips = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, tag = line.split()
        with wave.open(str(path.parent / name)) as w:
            if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (16000, 1, 2):
                raise SystemExit(f"{name}: need 16 kHz mono 16-bit")
            pcm = w.readframes(w.getnframes())
        clips.append({"name": name, "tag": tag, "pcm": pcm, "seconds": len(pcm) / BYTES_PER_S})
    return clips


async def run(args) -> int:
    clips = read_clips(Path(args.clips))
    out = Path(args.out or HERE / "recordings" / "stage1" / f"{args.label}-{time.strftime('%d%b-%H%M%S')}.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    wire, lag, sfu = Wire(), LoopLag(), SfuRtt()
    background = [asyncio.create_task(lag.run())]
    if not args.no_sfu:
        background.append(asyncio.create_task(sfu.run()))
    samples: List[Dict] = []
    billed = 0.0
    run_id = time.strftime("%Y%m%d-%H%M%S")
    orders = list(itertools.permutations(args.arms))
    print(f"{args.label} {run_id}: {', '.join(args.arms)} | {len(clips)} clips, "
          f"{sum(c['seconds'] for c in clips):.1f} s of audio, {args.rounds} round(s), "
          f"stream_type={args.stream_type} mode={args.mode}", flush=True)
    opens: List[float] = []
    async with aiohttp.ClientSession() as http:
        for rnd in range(args.rounds):
            stt_compare._sarvam_session = None                            # a new session's process starts without one
            warm = await asyncio.to_thread(stt_compare.warm_sarvam)       # and the agent warms it like this
            print(f"round {rnd + 1}: REST warm-up {warm}", flush=True)
            kept = Realtime(http, args.stream_type, args.mode)
            try:
                await kept.open()
                opens.append(kept.connect_ms)
            except Exception as err:
                print(f"FAIL round {rnd + 1}: the round's socket did not open: {kept.dead or err!r}", flush=True)
            for i, clip in enumerate(random.Random(f"{run_id}-{rnd}").sample(clips, len(clips))):
                order = orders[(rnd + i) % len(orders)]
                for arm in order:
                    s = {"label": args.label, "run": run_id, "arm": arm, "clip": clip["name"], "tag": clip["tag"], "round": rnd + 1, "turn": i + 1,
                         "order": ">".join(order), "seconds": round(clip["seconds"], 2), "at": time.strftime("%H:%M:%S")}
                    fresh = Realtime(http, args.stream_type, args.mode) if arm == "ws_new" else None
                    try:
                        if arm.startswith("rest"):
                            s.update(await through_rest(clip["pcm"], wire, kept, rest_opus if arm == "rest_opus" else stt_compare.sarvam_stt))
                            s["void"] = bool(s["handshakes"] or s["sends"] != 1)
                        else:
                            s.update(await through_socket(fresh or kept, clip["pcm"], SPEECH_SEEN_S if fresh else None))
                        s["stall_ms"] = round(lag.worst(s["marker"], s["done"]), 1)
                        s["sfu_ms"] = sfu.at(s["marker"])
                        if fresh:
                            billed += await fresh.end() or 0.0
                    except Exception as err:
                        s["error"] = f"{type(err).__name__}: {str(err)[:160]}"
                    for k in ("marker", "done"):
                        s.pop(k, None)
                    samples.append(s)
                    with out.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(s, ensure_ascii=False) + "\n")
                    print(f"  r{rnd + 1} {clip['seconds']:4.1f}s {arm:<9} " + (
                        f"FAIL {s['error']}" if s.get("error") else
                        f"{s['ms']:6.0f} ms" + (f" (network {s['pong_ms']:.0f})" if arm != "ws_new" and "pong_ms" in s else "")
                        + (f" connect {s['connect_ms']:.0f}" if "connect_ms" in s else "")
                        + (f" VOID handshakes {s['handshakes']} sends {s['sends']}" if s.get("void") else "")
                        + (f" STALL {s['stall_ms']:.0f}" if s["stall_ms"] > STALL_MS else "")
                        + f"  {s['text']!r}"), flush=True)
                    await asyncio.sleep(REST_BETWEEN_S)
            try:
                billed += await kept.end() or 0.0
            except Exception as err:
                print(f"FAIL round {rnd + 1}: closing the round's socket: {err!r}", flush=True)
    for task in background:
        task.cancel()
    await asyncio.gather(*background, return_exceptions=True)
    rtts = [ms for _, ms in sfu.samples]
    facts = {"label": args.label, "run": run_id, "facts": True, "sfu": rtts, "sfu_note": sfu.note, "ws_connect_ms": opens,
             "billed_realtime_s": round(billed, 2), "stream_type": args.stream_type, "mode": args.mode, "ended": time.strftime("%Y-%m-%d %H:%M:%S")}
    with out.open("a", encoding="utf-8") as f:
        f.write(json.dumps(facts) + "\n")
    print(f"\nsaved {out}")
    report([out])
    return 1 if any(s.get("error") for s in samples) else 0


# ---- the tables ---------------------------------------------------------------------------------------------------
def spread(xs: List[float]) -> str:
    if not xs:
        return "no results"
    s = sorted(xs)
    return (f"min {s[0]:5.0f} | median {statistics.median(s):5.0f} | p95 {s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))]:5.0f}"
            f"  (n={len(s)})")


def words(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def report(paths: List[Path], pool: bool = False) -> None:
    rows = [json.loads(line) for p in paths for line in Path(p).read_text(encoding="utf-8").splitlines()]
    if pool:
        for r in rows:
            r["label"] = f"{len(paths)} files together"
    for label in dict.fromkeys(r["label"] for r in rows):
        mine = [r for r in rows if r["label"] == label]
        facts = [r for r in mine if r.get("facts")]
        samples = [r for r in mine if not r.get("facts")]
        failed = [s for s in samples if s.get("error")]
        void = [s for s in samples if s.get("void")]
        good = [s for s in samples if not s.get("error") and not s.get("void")]
        by = collections.defaultdict(dict)
        for s in good:
            by[(s["run"], s["clip"], s["round"])][s["arm"]] = s
        groups = [("all", lambda s: True), ("one-word", lambda s: s["tag"] == "one-word"),
                  ("the rest", lambda s: s["tag"] != "one-word")]
        print(f"\n===== {label} =====")
        for f in facts:
            print(f"{f['run']} | SFU round trip: {spread(f['sfu'])} ms, {f['sfu_note']} | Realtime connect: "
                  f"{', '.join(f'{x:.0f}' for x in f['ws_connect_ms']) or '-'} ms | billed Realtime audio {f['billed_realtime_s']} s")
        print(f"Sarvam round trip at the marker (pong): {spread([s['pong_ms'] for s in good if s['arm'] == 'ws'])} ms")
        print("\nDELTA, REST minus streaming, same clip, same round (positive: streaming is faster)")
        for arm in ARMS[1:]:
            for name, keep in groups:
                d = [t["rest"]["ms"] - t[arm]["ms"] for t in by.values() if "rest" in t and arm in t and keep(t["rest"])]
                if d:
                    print(f"  {arm:<9} {name:<9} {spread(d)} | faster in {sum(x > 0 for x in d)} of {len(d)}")
        print("\nDELTA by the state of the line: the SFU round trip, mean of the pair's two markers (neither path moves it)")
        for arm in ARMS[1:]:
            for state, lo, hi in LINE:
                for name, keep in groups[:2]:
                    pairs = [(t["rest"], t[arm]) for t in by.values() if "rest" in t and arm in t and keep(t["rest"])
                             and t["rest"].get("sfu_ms") and t[arm].get("sfu_ms")
                             and lo <= (t["rest"]["sfu_ms"] + t[arm]["sfu_ms"]) / 2 < hi]
                    if pairs:
                        d = [r["ms"] - x["ms"] for r, x in pairs]
                        print(f"  {arm:<9} SFU {state:<9} ms {name:<8} {spread(d)} | faster in {sum(x > 0 for x in d)} of "
                              f"{len(d)} | medians {statistics.median(r['ms'] for r, _ in pairs):.0f} vs "
                              f"{statistics.median(x['ms'] for _, x in pairs):.0f}")
        print("\nMARKER -> TRANSCRIPT, ms")
        for arm in ARMS:
            for name, keep in groups:
                xs = [s["ms"] for s in good if s["arm"] == arm and keep(s)]
                if xs:
                    print(f"  {arm:<9} {name:<9} {spread(xs)}")
        for name, keep in (("turns 1-3", lambda s: s.get("turn", 99) <= 3), ("later", lambda s: 3 < s.get("turn", 99) < 99)):
            print(f"  session {name:<9}: " + " | ".join(
                f"{arm} median {statistics.median(xs):.0f} (n={len(xs)})" for arm in ARMS
                if (xs := [s["ms"] for s in good if s["arm"] == arm and keep(s)])))
        ws = [s for s in good if s["arm"] == "ws"]
        if ws:
            m = statistics.median([s["ms"] for s in ws])
            print(f"\nDECIDING NUMBER: Realtime final after end of speech, median {m:.0f} ms (target {TARGET_MS[0]}-"
                  f"{TARGET_MS[1]}, dead at {DEAD_MS}+)")
            print("  without one network round trip (pong -> answer; REST's first turns of a session still hold extra ones):")
            for arm in ("rest", "ws", "rest_opus"):
                for name, keep in groups:
                    xs = [s["ms"] - s["pong_ms"] for s in good if s["arm"] == arm and "pong_ms" in s and keep(s)]
                    if xs:
                        print(f"    {arm:<9} {name:<9} {spread(xs)}")
            seen = [p[0] - p[1] for s in ws for p in s["partials"] if p[1] is not None and p[0] < s["marker_s"]]
            print(f"\nPARTIALS behind live (audio covered vs time received): {spread([x * 1000 for x in seen])} ms")
            for name, keep in groups:
                some = [s for s in ws if keep(s)]
                early = [s for s in some if any(p[0] < s["marker_s"] for p in s["partials"])]
                whole = []
                for s in some:
                    hit = [p[0] for p in s["partials"] if p[0] < s["marker_s"] and words(p[2]) == words(s["text"])]
                    if hit:
                        whole.append((s["marker_s"] - hit[0]) * 1000)
                if some:
                    print(f"  {name:<9} a partial before the marker: {len(early)} of {len(some)} turns; one with the final's "
                          f"exact words: {len(whole)} of {len(some)}" + (f", {statistics.median(whole):.0f} ms early (median)" if whole else ""))
        rest = [s for s in samples if s["arm"].startswith("rest") and not s.get("error")]
        print(f"\nBIAS CHECK: fresh handshakes in timed REST calls: {sum(s['handshakes'] for s in rest)} in {len(rest)} calls; "
              f"second attempts {sum(s['sends'] - 1 for s in rest)}; void {len(void)}; failed samples {len(failed)}; "
              f"our own stalls > {STALL_MS:.0f} ms: {sum((s.get('stall_ms') or 0) > STALL_MS for s in good)} of {len(good)}")
        for s in failed:
            print(f"  FAILED {s['arm']} {s['clip']} r{s['round']}: {s['error']}")
        new = [s for s in good if s["arm"] == "ws_new"]
        if new:
            print(f"  ws_new connect: {spread([s['connect_ms'] for s in new])} ms; still not open at the marker in "
                  f"{sum(s['open_after_marker_ms'] > 0 for s in new)} of {len(new)}")
        print("\nWORDS (count x text)")
        for clip in dict.fromkeys(s["clip"] for s in good):
            some = [s for s in good if s["clip"] == clip]
            print(f"  {some[0]['seconds']}s {some[0]['tag']}")
            for name, arms in (("rest", ("rest",)), ("stream", ("ws", "ws_new")), ("opus", ("rest_opus",))):
                c = collections.Counter(s["text"] for s in some if s["arm"] in arms)
                if c:
                    print(f"    {name:<6} " + " | ".join(f"{n}x {t!r}" for t, n in c.most_common()))


# ---- how long an idle REST connection lives -------------------------------------------------------------------------
def keepalive() -> int:
    """One connection per gap, all idling at once: a keyless GET (404, nothing billed), the gap, the same GET again."""
    wire = Wire()
    lines: Dict[int, str] = {}

    def one(gap: int) -> None:
        s = requests.Session()
        s.mount("https://", HTTPAdapter(pool_connections=1, pool_maxsize=4))     # as stt_compare._session()
        try:
            s.get(stt_compare.SARVAM_WARM_URL, timeout=WAIT_S)
            before = sum(t == threading.get_ident() for t, _ in wire.connects)
            time.sleep(gap)
            t = time.perf_counter()
            s.get(stt_compare.SARVAM_WARM_URL, timeout=WAIT_S)
            ms = (time.perf_counter() - t) * 1000
            again = [m for tid, m in wire.connects if tid == threading.get_ident()][before:]
            lines[gap] = f"idle {gap:3d} s: " + (f"NEW connection, handshake {again[0]:.0f} ms of {ms:.0f} ms" if again
                                                  else f"reused, {ms:.0f} ms")
        except requests.RequestException as err:
            lines[gap] = f"idle {gap:3d} s: FAILED {type(err).__name__}"

    threads = [threading.Thread(target=one, args=(g,)) for g in KEEPALIVE_GAPS_S]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("\n".join(lines[g] for g in KEEPALIVE_GAPS_S))
    return 1 if any("FAILED" in v for v in lines.values()) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Sarvam REST vs Realtime speech-to-text, back to back.")
    ap.add_argument("--label", default="run", help="the connection it ran on (home-wifi, hotspot, wired, ...)")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--arms", default="rest,ws", help=f"comma-separated, from {', '.join(ARMS)}")
    ap.add_argument("--clips", default=str(HERE / "recordings" / "stage1_clips.txt"))
    ap.add_argument("--stream-type", default="fast", choices=["fast", "balanced", "simulated"])
    ap.add_argument("--mode", default=stt_compare.SARVAM_MODE)
    ap.add_argument("--out")
    ap.add_argument("--no-sfu", action="store_true", help="skip the LiveKit round trip")
    ap.add_argument("--report", nargs="+", metavar="JSONL")
    ap.add_argument("--pool", action="store_true", help="--report: all files as one set")
    ap.add_argument("--keepalive", action="store_true")
    args = ap.parse_args()
    if args.report:
        report([Path(p) for p in args.report], args.pool)
        return 0
    if args.keepalive:
        return keepalive()
    if not (os.getenv("SARVAM_API_KEY") or "").strip():
        raise SystemExit("missing: SARVAM_API_KEY")
    args.arms = args.arms.split(",")
    if set(args.arms) - set(ARMS):
        raise SystemExit(f"--arms: from {', '.join(ARMS)}")
    if not args.no_sfu:
        import dev_token, rtc_stats  # noqa: E401, F401
    if "rest_opus" in args.arms:
        to_opus(bytes(CHUNK))           # loads the encoder now, not inside a timed call
    steady()
    return asyncio.run(run(args))


if __name__ == "__main__":
    sys.exit(main())
