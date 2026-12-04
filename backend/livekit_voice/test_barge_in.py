"""Step 7: Speaker.interrupt() + BrainTurns.stop_acks() (stage 1); pause / resume + the BargeIn rules, the own-words
check and never resuming while a check runs (stage 2); the interrupted-reply report (stage 3).
Offline, no network.

Run from backend/livekit_voice with the agent venv:  .venv/Scripts/python test_barge_in.py
Fakes: an audio source with a real-time playout clock (at most 1 s queued, as rtc.AudioSource), Sarvam streams that
deliver 100 ms chunks every 40 ms, a fake brain. The last part times interrupt() against a real rtc.AudioSource.
"""
import asyncio
import json
import logging
import statistics
import sys
import time

import numpy as np

sys.path.insert(0, ".")
logging.basicConfig(level=logging.WARNING)
import agent  # noqa: E402

RATE = 24000
fails = 0


def check(cond, msg, detail=""):
    global fails
    fails += 0 if cond else 1
    print(("  PASS " if cond else "  FAIL ") + msg + (f"  [{detail}]" if detail and not cond else ""))


class Src:
    """Real-time playout clock: a frame plays after the ones before it; at most 1 s queued."""
    def __init__(self):
        self.end, self.captured = 0.0, []   # (time captured, value)
        self.cleared = 0

    @property
    def queued_duration(self):
        return max(0.0, self.end - time.perf_counter())

    async def capture_frame(self, f):
        while self.end - time.perf_counter() > 1.0:
            await asyncio.sleep(0.005)
        start = max(time.perf_counter(), self.end)
        self.end = start + f.samples_per_channel / f.sample_rate
        self.captured.append((time.perf_counter(), int.from_bytes(bytes(f.data)[:2], "little", signed=True)))

    async def wait_for_playout(self):
        while time.perf_counter() < self.end:
            await asyncio.sleep(0.005)

    def clear_queue(self):
        self.cleared += 1
        self.end = time.perf_counter()


class Stream:
    """A Sarvam stream: `length` s of audio (sample value `value`) in 100 ms chunks every `every` s after `delay`."""
    made = []

    def __init__(self, text, language, http, length=3.0, value=2000, delay=0.05, every=0.04):
        self.text, self.sample_rate, self.length, self.value = text, RATE, length, value
        self.delay, self.every = delay, every
        self.error, self.first_ms, self.total_ms, self.audio_bytes = None, None, None, 0
        self.fallback, self.broken, self.stream_error = None, False, None
        self.started = self.cancelled = False
        self.sent_chunks = 0
        self._q = asyncio.Queue()
        self._first = asyncio.get_running_loop().create_future()
        Stream.made.append(self)

    async def run(self):
        self.started = True
        t0 = time.perf_counter()
        try:
            await asyncio.sleep(self.delay)
            chunk = self.value.to_bytes(2, "little", signed=True) * (RATE // 10)
            for _ in range(int(round(self.length * 10))):
                if self.first_ms is None:
                    self.first_ms = int((time.perf_counter() - t0) * 1000)
                self.audio_bytes += len(chunk)
                self.sent_chunks += 1
                self._q.put_nowait(chunk)
                if not self._first.done():
                    self._first.set_result(True)
                await asyncio.sleep(self.every)
        except asyncio.CancelledError:
            self.cancelled = True
            raise
        finally:
            self.total_ms = int((time.perf_counter() - t0) * 1000)
            if not self._first.done():
                self._first.set_result(False)
            self._q.put_nowait(None)

    async def first_audio(self):
        return await asyncio.shield(self._first)

    async def chunks(self):
        while True:
            c = await self._q.get()
            if c is None:
                return
            yield c


def stream_factory(**kw):
    return lambda text, language, http: Stream(text, language, http, **{**kw, **STREAM_KW.get(text, {})})


STREAM_KW = {}


async def make(source=None, streaming=True, **kw):
    msgs = []

    async def publish(topic, data):
        msgs.append((time.perf_counter(), topic, json.loads(data)))
    sp = agent.Speaker(source or Src(), publish, agent.SessionStats(), streaming=streaming,
                       open_stream=stream_factory(**kw), synth=kw.get("synth") or (lambda t, l: None))
    return sp, msgs


def of(msgs, typ, rid=None):
    return [m for _, _, m in msgs if m.get("type") == typ and (rid is None or m.get("id") == rid)]


async def wait_for(cond, timeout=5.0):
    t0 = time.perf_counter()
    while not cond():
        if time.perf_counter() - t0 > timeout:
            return False
        await asyncio.sleep(0.005)
    return True


async def t_cut_playing():
    print("1. cut a reply while it plays (3 s reply, cut ~1 s after its first audio)")
    Stream.made.clear()
    src = Src()
    sp, msgs = await make(src)
    sp.say("utt-001", "first", "hi-IN", time.perf_counter())
    sp.say("utt-002", "second", "hi-IN", time.perf_counter())
    sp.say("utt-003", "third", "hi-IN", time.perf_counter())
    await wait_for(lambda: of(msgs, "reply_audio", "utt-001"))
    first_audio = src.captured[0][0]
    await asyncio.sleep(1.0 - (time.perf_counter() - first_audio))
    check(len(Stream.made) == 3 and Stream.made[1].started and not Stream.made[2].started,
          "before: 2 streams open (playing + next), the third waiting")
    t_call = time.perf_counter()
    r = await sp.interrupt()
    frames_after = [t for t, _ in src.captured if t > t_call]
    check(r is not None and r["rid"] == "utt-001", "interrupt() reports the cut reply", r)
    check(src.cleared == 1 and src.queued_duration == 0.0, "track queue cleared (clear_queue called once)")
    check(not frames_after, "no frame pushed after interrupt()", len(frames_after))
    check(abs(r["played_ms"] - 1000) <= 60, "played_ms ~= real played time (1000 ms +-60)", r["played_ms"])
    done = of(msgs, "reply_audio_done")
    d1 = next((m for m in done if m["id"] == "utt-001"), None)
    check(d1 is not None and d1.get("interrupted") is True and d1.get("played_ms") == r["played_ms"],
          "reply_audio_done utt-001 with interrupted: true and played_ms", d1)
    d2 = next((m for m in done if m["id"] == "utt-002"), None)
    d3 = next((m for m in done if m["id"] == "utt-003"), None)
    check(d2 and d2["interrupted"] and d2["played_ms"] == 0 and d3 and d3["interrupted"] and d3["played_ms"] == 0,
          "the 2 waiting replies dropped: reply_audio_done interrupted, played_ms 0", done)
    check(r["dropped"] == ["utt-002", "utt-003"], "dropped list in order", r["dropped"])
    check(Stream.made[0].cancelled and Stream.made[1].cancelled, "both open Sarvam streams cancelled")
    check(not Stream.made[2].started, "the waiting third stream was never started (never billed)")
    chunks_then = [s.sent_chunks for s in Stream.made]
    await asyncio.sleep(0.3)
    check([s.sent_chunks for s in Stream.made] == chunks_then, "no more chunks fetched after interrupt()")
    check(not of(msgs, "reply_audio", "utt-002") and not of(msgs, "reply_audio", "utt-003"),
          "no reply_audio for the dropped replies")
    check(sp.pending == 0 and not sp.busy() and not sp.playing and sp._open == 0 and not sp._waiting,
          "speaker idle: pending 0, not busy, nothing open or waiting")
    check(not sp.guarded(), "speak guard off at once after interrupt (no tail: the user is speaking)")
    check(len(done) == 3 and all(m["id"] in ("utt-001", "utt-002", "utt-003") for m in done),
          "exactly one reply_audio_done per reply", done)
    check(r["stop_ms"] < 5, f"stop time: queue cleared {r['stop_ms']:.2f} ms after the call (< 5)")
    check(r["done_ms"] < 50, f"everything stopped and sent in {r['done_ms']:.2f} ms (< 50)")
    # 5. the session carries on
    STREAM_KW["after"] = {"length": 0.4}
    sp.say("utt-004", "after", "hi-IN", time.perf_counter())
    await asyncio.wait_for(sp.idle(), 5)
    d4 = of(msgs, "reply_audio_done", "utt-004")
    check(of(msgs, "reply_audio", "utt-004") and d4 and "interrupted" not in d4[0],
          "a reply after the interrupt plays normally (done without interrupted)", d4)
    await sp.close()
    return r


async def t_complete_stream_total():
    print("2. a short reply whose stream has fully arrived: total_ms known")
    Stream.made.clear()
    STREAM_KW["short"] = {"length": 2.0, "every": 0.005}
    src = Src()
    sp, msgs = await make(src)
    sp.say("utt-010", "short", "hi-IN", time.perf_counter())
    await wait_for(lambda: Stream.made and Stream.made[0].total_ms is not None)
    await asyncio.sleep(0.5)
    r = await sp.interrupt()
    check(r["total_ms"] == 2000, "total_ms = 2000 (whole stream arrived)", r)
    check(300 <= r["played_ms"] <= 700, "played_ms ~= 500", r["played_ms"])
    d = of(msgs, "reply_audio_done", "utt-010")
    check(len(d) == 1 and d[0]["total_ms"] == 2000 and d[0]["interrupted"], "message carries total_ms", d)
    await sp.close()


async def t_before_first_audio():
    print("3. cut while the reply is still waiting for its first audio")
    Stream.made.clear()
    STREAM_KW["slow"] = {"delay": 1.0}
    sp, msgs = await make()
    sp.say("utt-020", "slow", "hi-IN", time.perf_counter())
    await asyncio.sleep(0.2)
    r = await sp.interrupt()
    check(r is not None and r["played_ms"] is None and r["total_ms"] is None, "nothing played yet", r)
    d = of(msgs, "reply_audio_done", "utt-020")
    check(len(d) == 1 and d[0]["interrupted"] and d[0]["played_ms"] == 0, "page told: interrupted, played 0", d)
    await asyncio.sleep(1.2)
    check(not of(msgs, "reply_audio", "utt-020"), "reply_audio never sent afterwards")
    check(Stream.made[0].cancelled and sp.pending == 0, "stream cancelled, speaker idle")
    await sp.close()


async def t_ack():
    print("4. cut while the cached ack plays (a reply queued behind it)")
    Stream.made.clear()
    src = Src()
    sp, msgs = await make(src)
    pcm = (1000).to_bytes(2, "little", signed=True) * int(RATE * 0.6)
    check(sp.ack("utt-030", pcm, RATE, time.perf_counter()), "ack queued")
    await wait_for(lambda: src.captured)
    STREAM_KW["behind"] = {"delay": 0.3}
    sp.say("utt-030", "behind", "hi-IN", time.perf_counter())
    await asyncio.sleep(0.15)
    t_call = time.perf_counter()
    r = await sp.interrupt()
    check(r is not None and r["ack"] and r["rid"] == "utt-030", "the ack was the item cut", r)
    check(not [t for t, _ in src.captured if t > t_call], "no ack frame after interrupt()")
    d = of(msgs, "reply_audio_done", "utt-030")
    check(len(d) == 1 and d[0]["interrupted"] and d[0]["played_ms"] == 0,
          "one reply_audio_done for the reply behind the ack (the ack itself sends none)", d)
    await asyncio.sleep(0.5)
    check(not of(msgs, "reply_audio") and sp.pending == 0 and not sp.playing, "nothing else played; idle")
    await sp.close()


async def t_nothing():
    print("5. interrupt() with nothing playing or waiting")
    sp, msgs = await make()
    r = await sp.interrupt()
    check(r is None and not msgs, "returns None, sends nothing")
    await sp.close()
    check(await sp.interrupt() is None, "after close(): None")


async def t_rest():
    print("6. streaming off (REST path): cut while playing")
    src = Src()

    class Speech:
        pcm = (3000).to_bytes(2, "little", signed=True) * (RATE * 2)
        sample_rate, tts_ms, error = RATE, 10, None
    sp, msgs = await make(src, streaming=False, synth=lambda t, l: Speech())
    sp.say("utt-040", "rest", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    await asyncio.sleep(0.6)
    r = await sp.interrupt()
    check(r["total_ms"] == 2000 and 450 <= r["played_ms"] <= 750, "total 2000, played ~600", r)
    d = of(msgs, "reply_audio_done", "utt-040")
    check(len(d) == 1 and d[0]["interrupted"], "interrupted reply_audio_done", d)
    await sp.close()


async def t_stop_acks():
    print("7. BrainTurns.stop_acks(): no ack for a slow turn once stopped; its reply still comes")
    acks, spoken, sent = [], [], []

    async def brain(payload):
        await asyncio.sleep(1.0)
        return {"reply": {"reply_text": "ok", "action": "answer"}}

    async def publish(topic, data):
        sent.append(json.loads(data))
    turns = agent.BrainTurns(brain, publish, agent.SessionStats(), "u1", None, "c1",
                             speak=lambda rid, text, lang, ended: spoken.append(rid),
                             ack=lambda rid, lang, ended: acks.append(rid) or True, ack_after_s=0.6)
    prev, done = turns._next()
    task = asyncio.create_task(turns._turn(prev, "hello", ["utt-050"], "hi", 800, time.perf_counter(), own=done))
    await asyncio.sleep(0.2)
    n = turns.stop_acks()
    check(n == 1, "one ack timer was pending and is stopped", n)
    await task
    check(not acks, "no ack played", acks)
    check(spoken == ["utt-050"] and any(m.get("type") == "reply_meta" for m in sent), "the reply still came")
    # control: without stop_acks the ack fires
    acks.clear()
    prev, done2 = turns._next()
    done.set_result(None)
    await turns._turn(prev, "hello", ["utt-051"], "hi", 800, time.perf_counter(), own=done2)
    check(acks == ["utt-051"], "control: without stop_acks the ack fires", acks)
    check(turns.stop_acks() == 0, "no timers left after the turn")


async def t_real_source():
    print("8. stop time against a real rtc.AudioSource (24 kHz, 1 s queue), 20 cuts")
    from livekit import rtc
    stops, dones, after = [], [], []
    for i in range(20):
        Stream.made.clear()
        src = rtc.AudioSource(RATE, 1)
        sp, msgs = await make(src)
        sp.say(f"utt-{i}", "real", "hi-IN", time.perf_counter())
        await wait_for(lambda: of(msgs, "reply_audio"))
        await asyncio.sleep(0.3 + 0.05 * i)
        q = src.queued_duration
        r = await sp.interrupt()
        stops.append(r["stop_ms"])
        dones.append(r["done_ms"])
        after.append(src.queued_duration)
        check(q > 0.2, f"cut {i}: audio was queued when cut ({q * 1000:.0f} ms)") if i == 0 else None
        await sp.close()
        await src.aclose()
    check(max(after) == 0.0, "queued_duration 0 right after every interrupt()", after)
    print(f"     queue cleared: p50 {statistics.median(stops):.2f} ms, max {max(stops):.2f} ms | "
          f"all stopped + messages sent: p50 {statistics.median(dones):.2f} ms, max {max(dones):.2f} ms")
    check(max(stops) < 5 and max(dones) < 50, "stop < 5 ms, all done < 50 ms")
    return statistics.median(stops), max(stops), statistics.median(dones), max(dones)


# ---- Stage 2: pause / resume and the BargeIn rules ------------------------------------------------------------

class PlaySrc(Src):
    """Src that also keeps what really plays: each frame is scheduled [start, end) on the playout clock;
    clear_queue() discards the frames that haven't started (the one playing now counts as played)."""
    def __init__(self):
        super().__init__()
        self.sched = []   # [start, end, value]

    async def capture_frame(self, f):
        # As rtc.AudioSource: the frame counts as queued at once (queued_duration), then waits for room; a capture
        # still waiting when the queue is cleared lands in the empty queue.
        dur = f.samples_per_channel / f.sample_rate
        start = max(time.perf_counter(), self.end)
        self.end = start + dur
        epoch = self.cleared
        while start - time.perf_counter() > 1.0 and epoch == self.cleared:
            await asyncio.sleep(0.005)
        if epoch != self.cleared:
            start = max(time.perf_counter(), self.end if self.end > time.perf_counter() else 0)
            self.end = start + dur
        value = int.from_bytes(bytes(f.data)[:2], "little", signed=True)
        self.sched.append([start, start + dur, value])
        self.captured.append((time.perf_counter(), value))

    def clear_queue(self):
        t = time.perf_counter()
        self.sched = [e for e in self.sched if e[0] < t - 0.002]   # not begun (2 ms: one network tick)
        super().clear_queue()

    def played(self):
        return [v for _, _, v in self.sched]


class RampStream(Stream):
    """Frame k (20 ms) of the reply has the sample value k + 1, so the played order can be checked frame by frame."""
    async def run(self):
        self.started = True
        t0 = time.perf_counter()
        try:
            await asyncio.sleep(self.delay)
            n = RATE // 50
            frames = int(round(self.length * 50))
            for i in range(0, frames, 5):
                chunk = b"".join((k + 1).to_bytes(2, "little", signed=True) * n for k in range(i, min(frames, i + 5)))
                if self.first_ms is None:
                    self.first_ms = int((time.perf_counter() - t0) * 1000)
                self.audio_bytes += len(chunk)
                self._q.put_nowait(chunk)
                if not self._first.done():
                    self._first.set_result(True)
                await asyncio.sleep(self.every)
        except asyncio.CancelledError:
            self.cancelled = True
            raise
        finally:
            self.total_ms = int((time.perf_counter() - t0) * 1000)
            if not self._first.done():
                self._first.set_result(False)
            self._q.put_nowait(None)


async def ramp_speaker(length):
    msgs = []

    async def publish(topic, data):
        msgs.append((time.perf_counter(), topic, json.loads(data)))
    src = PlaySrc()
    sp = agent.Speaker(src, publish, agent.SessionStats(), streaming=True,
                       open_stream=lambda t, l, h: RampStream(t, l, h, length=length))
    return sp, src, msgs


def continuity(seq, frames):
    """(ok, repeats): the played frame values go 1..frames with steps of +1, or 0 (one frame played again after a
    pause), never a skip."""
    steps = [b - a for a, b in zip(seq, seq[1:])]
    ok = bool(seq) and seq[0] == 1 and seq[-1] == frames and all(s in (0, 1) for s in steps)
    return ok, steps.count(0)


async def t_pause_resume_exact():
    print("9. pause / resume: playback goes on from the exact played position (2 s reply, 2 pauses)")
    sp, src, msgs = await ramp_speaker(2.0)
    sp.say("utt-100", "ramp", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    t_first = src.captured[0][0]
    await asyncio.sleep(0.5 - (time.perf_counter() - t_first))
    p1 = sp.pause()
    check(p1 is not None and 440 <= p1["played_ms"] <= 520 and p1["queued_ms"] > 0,
          "pause 1 at ~0.5 s: played_ms from cursor - queued, rounded down to a frame", p1)
    n_before = len(src.captured)
    await asyncio.sleep(0.4)
    check(len(src.captured) == n_before and sp.paused and sp.playing and sp.busy(),
          "nothing pushed while paused; still 'playing' (busy, guard)")
    check(not of(msgs, "reply_audio_done"), "no reply_audio_done during the pause")
    r1 = sp.resume()
    check(r1 is not None and r1["from_ms"] == p1["played_ms"], "resume from the same position", (r1, p1))
    await asyncio.sleep(0.6)
    p2 = sp.pause()
    await asyncio.sleep(0.3)
    sp.resume()
    await asyncio.wait_for(sp.idle(), 6)
    ok, repeats = continuity(src.played(), 100)
    check(ok, "played frames 1..100 in order, no frame skipped", src.played()[:5])
    check(repeats <= 2, f"at most one 20 ms frame played again per pause ({repeats} for 2 pauses)")
    d = of(msgs, "reply_audio_done", "utt-100")
    check(len(d) == 1 and "interrupted" not in d[0], "one normal reply_audio_done at the end", d)
    check(p2 is not None and sp.pauses == 2 and not sp.paused, "2 pauses counted, not paused at the end")
    await sp.close()


async def t_pause_in_drain():
    print("10. pause while the last audio drains (everything already pushed): resume replays the rest")
    sp, src, msgs = await ramp_speaker(0.6)
    sp.say("utt-101", "ramp", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    t_first = src.captured[0][0]
    await wait_for(lambda: len(src.captured) >= 30)   # all 30 frames pushed: the item waits for playout
    await asyncio.sleep(max(0, 0.3 - (time.perf_counter() - t_first)))
    p = sp.pause()
    await asyncio.sleep(0.5)
    check(not of(msgs, "reply_audio_done"), "the wait for playout did not end the reply while paused")
    sp.resume()
    t_res = time.perf_counter()
    await asyncio.wait_for(sp.idle(), 3)
    done_at = next(t for t, _, m in msgs if m.get("type") == "reply_audio_done")
    ok, repeats = continuity(src.played(), 30)
    check(ok and repeats <= 1, "all 30 frames played in order, at most 1 repeated", src.played())
    check(0.2 <= done_at - t_res <= 0.45, f"done {done_at - t_res:.2f} s after resume (~0.3 s left)", p)
    await sp.close()


async def t_interrupt_while_paused():
    print("11. interrupt while paused: played_ms = the pause position; nothing more plays")
    sp, src, msgs = await ramp_speaker(2.0)
    sp.say("utt-102", "ramp", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    await asyncio.sleep(0.7)
    p = sp.pause()
    await asyncio.sleep(0.2)
    r = await sp.interrupt()
    check(r["played_ms"] == p["played_ms"], "played_ms equals the pause position", (r, p))
    d = of(msgs, "reply_audio_done", "utt-102")
    check(len(d) == 1 and d[0]["interrupted"] and d[0]["played_ms"] == p["played_ms"], "interrupted message", d)
    n = len(src.captured)
    await asyncio.sleep(0.4)
    check(len(src.captured) == n and not sp.paused and not sp.playing and sp.pending == 0, "nothing more; idle")
    await sp.close()


async def t_pause_edges():
    print("12. pause / resume edges")
    sp, src, msgs = await ramp_speaker(0.4)
    check(sp.pause() is None and sp.resume() is None, "nothing playing: pause() and resume() return None")
    sp.say("utt-103", "ramp", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    check(sp.pause() is not None and sp.pause() is None, "a second pause() while paused: None")
    sp.resume()
    check(sp.resume() is None, "a second resume(): None")
    await asyncio.wait_for(sp.idle(), 3)
    await sp.close()
    check(sp.pause() is None, "after close(): None")


async def t_ack_pause():
    print("13. pause / resume during the ack")
    src = PlaySrc()

    async def publish(topic, data):
        pass
    sp = agent.Speaker(src, publish, agent.SessionStats(), streaming=True, open_stream=stream_factory())
    n = RATE // 50
    pcm = b"".join((k + 1).to_bytes(2, "little", signed=True) * n for k in range(30))   # 0.6 s
    sp.ack("utt-104", pcm, RATE, time.perf_counter())
    await wait_for(lambda: src.captured)
    await asyncio.sleep(0.25)
    sp.pause()
    await asyncio.sleep(0.3)
    sp.resume()
    await asyncio.wait_for(sp.idle(), 3)
    ok, repeats = continuity(src.played(), 30)
    check(ok and repeats <= 1, "ack frames 1..30 in order after a pause", src.played())
    await sp.close()


def loud(seconds, dbfs, rate=16000):
    """Noise at the given RMS level (dBFS), as 16 kHz PCM pieces of 32 ms (as VAD windows)."""
    rng = np.random.default_rng(int(seconds * 1000) + int(-dbfs))
    a = rng.normal(0, 32768 * 10 ** (dbfs / 20), int(seconds * rate))
    pcm = np.clip(a, -32768, 32767).astype(np.int16).tobytes()
    step = 512 * 2
    return [pcm[i:i + step] for i in range(0, len(pcm), step)]


class FakeCheck:
    """Each call takes the next answer: an int n = n words of the user's (none in the reply), a list = those word
    tokens, None = a Sarvam error. delays: per call (else `delay`); float("inf") = a check that hangs."""
    def __init__(self, words, delay=0.3, delays=None):
        self.words, self.delay, self.delays, self.calls, self.pcm_s = list(words), delay, list(delays or []), 0, []

    async def __call__(self, pcm):
        self.calls += 1
        self.pcm_s.append(len(pcm) / 2 / 16000)
        d = self.delays.pop(0) if self.delays else self.delay
        await asyncio.sleep(3600 if d == float("inf") else d)
        w = self.words.pop(0) if self.words else 0
        if w is None:
            return None, "http_500"
        return (w if isinstance(w, list) else [f"userword{i}" for i in range(w)]), ""


async def drive(barge, seconds, dbfs, pre_s=0.0):
    """Feeds a candidate's VAD windows in real time: speech_duration grows by 32 ms per window. Returns end()."""
    pieces = loud(seconds + 0.5, dbfs)
    buf = pieces[:16]   # ~0.5 s of prefix padding, as the VAD's START frames
    speech, t = 0.0, time.perf_counter()
    for p in pieces[16:]:
        buf.append(p)
        speech += 0.032
        barge.progress(speech, buf, 16000)
        await asyncio.sleep(max(0, t + speech - time.perf_counter()))
    return await barge.end(speech, buf, 16000)


def log_capture(timed=None):
    got = []

    class H(logging.Handler):
        def emit(self, r):
            got.append(r.getMessage())
            if timed is not None:
                timed.append((time.perf_counter(), r.getMessage()))
    h = H()
    agent.logger.addHandler(h)
    agent.logger.setLevel(logging.INFO)
    return got, h


async def barge_setup(length=4.0, text="ramp", **kw):
    sp, src, msgs = await ramp_speaker(length)
    stopped = []
    check_fn = kw.pop("check")
    b = agent.BargeIn(sp, lambda: stopped.append(1) or 1, check=check_fn, **kw)
    sp.say("utt-200", text, "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    await asyncio.sleep(0.3)
    return sp, src, msgs, b, stopped


async def t_barge_commit():
    print("14a. BargeIn: loud speech, Sarvam hears 3 words -> pause at 0.3 s, commit at 0.6 s")
    got, h = log_capture()
    fc = FakeCheck([3])
    sp, src, msgs, b, stopped = await barge_setup(check=fc)
    check(b.start(1.0), "speech while speaking -> a candidate")
    keep = await drive(b, 1.2, -22)
    check(keep, "end(): kept (committed) -> goes to STT and the brain")
    check(fc.calls == 1 and stopped, "one Sarvam check; ack timers stopped")
    d = of(msgs, "reply_audio_done", "utt-200")
    check(len(d) == 1 and d[0]["interrupted"], "the reply was interrupted", d)
    pause = [l for l in got if "barge-in: pause at speech" in l]
    commit = [l for l in got if "barge-in: COMMIT" in l]
    checkl = [l for l in got if "Sarvam check 1: 3 words" in l]
    check(pause and "dBFS" in pause[0] and pause[0].startswith("barge-in: pause at speech 0.3"), "pause logged with dBFS",
          pause)
    check(checkl and "checks in the last minute (cap 10)" in checkl[0], "check logged with the count per minute", checkl)
    check(commit and "dBFS" in commit[0] and "-30.0" in commit[0], "commit logged with level and bar", commit)
    check(b.counts["commits"] == 1 and b.counts["resumes"] == 0, "counts", b.counts)
    agent.logger.removeHandler(h)
    await sp.close()


async def t_barge_resume():
    print("14b. BargeIn: loud speech, 1 word -> no commit; resumes 1.5 s after the pause, from the played position")
    got, h = log_capture()
    fc = FakeCheck([1, 1])
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, check=fc)
    b.start(1.0)
    t0 = time.perf_counter()
    keep = await drive(b, 1.3, -22)
    check(not keep, "end(): ignored (not committed)")
    await wait_for(lambda: any("barge-in: resume" in l for l in got), 3)
    resume_at = time.perf_counter()
    paused_at = t0 + 0.3
    check(1.4 <= resume_at - paused_at <= 1.7, f"resumed {resume_at - paused_at:.2f} s after the pause (1.5)")
    await asyncio.wait_for(sp.idle(), 8)
    ok, repeats = continuity(src.played(), 150)
    check(ok and repeats <= 1, "the whole reply played, in order, nothing lost", src.played()[-3:])
    d = of(msgs, "reply_audio_done", "utt-200")
    check(len(d) == 1 and "interrupted" not in d[0] and not stopped, "finished normally; ack timers untouched")
    res = [l for l in got if "barge-in: resume after" in l]
    ign = [l for l in got if "not committed, speech ignored" in l]
    check(res and "dBFS" in res[0] and ign and "dBFS" in ign[0], "resume and ignore logged with dBFS", (res, ign))
    check(fc.calls == 2, f"2 checks (0.6 s, then a re-check 0.5 s later) {fc.calls}")
    agent.logger.removeHandler(h)
    await sp.close()


async def t_barge_quiet():
    print("14c. BargeIn: quiet speech (-40 dBFS, bar -30) -> no Sarvam check, resume, ignored")
    got, h = log_capture()
    fc = FakeCheck([5])
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, check=fc, resume_s=0.5)
    b.start(1.0)
    keep = await drive(b, 0.9, -40)
    check(not keep and fc.calls == 0, "ignored, no check (below the bar)")
    below = [l for l in got if "below the bar -30.0" in l]
    check(below and "-40." in below[0] or "-39." in below[0], "below-bar decision logged with its level", below)
    await asyncio.wait_for(sp.idle(), 8)
    check(continuity(src.played(), 150)[0], "reply resumed and finished")
    agent.logger.removeHandler(h)
    await sp.close()


async def t_barge_short():
    print("14d. BargeIn: 0.4 s burst (paused, never reaches 0.6 s) -> ignored, resume")
    fc = FakeCheck([5])
    sp, src, msgs, b, stopped = await barge_setup(length=2.0, check=fc, resume_s=0.5)
    b.start(1.0)
    keep = await drive(b, 0.4, -20)
    check(not keep and fc.calls == 0 and sp.paused, "ignored, no check, still paused until the resume time")
    await asyncio.wait_for(sp.idle(), 6)
    check(continuity(src.played(), 100)[0] and b.counts["resumes"] == 1, "resumed and finished")
    await sp.close()


async def t_barge_cap():
    print("14e. BargeIn: Sarvam checks capped per minute (cap 2): the 3rd candidate gets no check")
    got, h = log_capture()
    fc = FakeCheck([1, 1, 1, 1], delay=0.05)
    sp, src, msgs, b, stopped = await barge_setup(length=8.0, check=fc, resume_s=0.2, checks_per_min=2,
                                                  max_checks=1)
    for _ in range(3):
        b.start(1.0)
        await drive(b, 0.7, -20)
        await asyncio.sleep(0.25)
    check(fc.calls == 2 and b.counts["capped"] == 1, f"2 checks, 1 capped {b.counts}")
    cap = [l for l in got if "cap 2 a minute reached" in l]
    check(cap and "dBFS" in cap[0], "cap logged with level", cap)
    agent.logger.removeHandler(h)
    await sp.close()


async def t_barge_recheck_and_wait():
    print("14f. BargeIn: re-check commits; a check still running at the end of speech is waited for")
    fc = FakeCheck([1, 2], delay=0.2)
    sp, src, msgs, b, stopped = await barge_setup(length=4.0, check=fc)
    b.start(1.0)
    check(await drive(b, 1.2, -22) and fc.calls == 2, "1 word, then 2 words on the re-check -> committed")
    await sp.close()
    fc = FakeCheck([3], delay=0.6)
    sp, src, msgs, b, stopped = await barge_setup(length=4.0, check=fc)
    b.start(1.0)
    check(await drive(b, 0.65, -22), "speech ended at 0.65 s with the check running -> waited, committed")
    await sp.close()
    fc = FakeCheck([None], delay=0.05)
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, check=fc, resume_s=0.3, max_checks=1)
    b.start(1.0)
    check(not await drive(b, 0.8, -22), "Sarvam error -> no commit (ignored)")
    await asyncio.wait_for(sp.idle(), 8)
    await sp.close()


async def t_barge_not_speaking():
    print("14g. BargeIn: speech while the agent is silent is not a candidate")
    sp, src, msgs = await ramp_speaker(0.3)
    b = agent.BargeIn(sp, lambda: 0, check=FakeCheck([]))
    check(not b.start(0.0), "nothing playing, no tail -> not a candidate")
    await sp.close()


R0 = "Hawa Mahal ko Maharaja Sawai Pratap Singh ne 1799 mein banwaya tha. Yeh Jaipur ke purane shehar mein hai."


def t_tokens():
    print("16. word tokens and the own-words count (memory only)")
    check(agent.word_tokens("Hawa Mahal, ko 1799 mein!") == ["hawa", "mahal", "ko", "mein"],
          "lower case, punctuation and bare numbers dropped", agent.word_tokens("Hawa Mahal, ko 1799 mein!"))
    reply = agent.word_tokens("Hotel Banjara Inn, near the old city.")
    check(agent.own_words(["banjaara", "inn", "hotel"], reply) == 3, "a close spelling counts (banjaara / banjara)")
    check(agent.own_words(["ruko", "udaipur", "batao"], reply) == 0, "the user's own words don't")
    check(agent.word_tokens("मुझे गोवा जाना है।") == ["मुझे", "गोवा", "जाना", "है"], "Devanagari words kept whole",
          agent.word_tokens("मुझे गोवा जाना है।"))
    r0 = agent.word_tokens(R0)
    q = agent.content_words(agent.word_tokens("Jaipur mein ghoomne ke liye best time kya hai"))
    check(q == ["jaipur", "ghoomne", "liye", "best", "time"] and agent.own_words(q, r0) == 1,
          "function words (mein, ke, kya, hai) left out of the echo share: 1 of 5, not 4 of 9", q)


async def t_echo():
    print("17. own echo: the check hears the reply's own words -> no commit, resume as a false trigger")
    got, h = log_capture()
    echo = agent.word_tokens("Maharaja Sawai Pratap Singh ne banwaya")   # what Sarvam hears of R0
    fc = FakeCheck([echo, echo[:3]])
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, text=R0, check=fc, echo_match=0.6)
    check(sp.current_text() == R0, "current_text() = the reply being played")
    b.start(1.0)
    keep = await drive(b, 1.3, -22)
    check(not keep and b.counts["commits"] == 0 and b.counts["echo"] >= 1, "not committed; counted as own echo",
          b.counts)
    line = [l for l in got if "looks like own echo" in l]
    check(line and "(5 of 5 words)" in line[0], "logged 'looks like own echo (N of M words)'", line)
    check(not any(w in l.lower() for l in got for w in ("maharaja", "sawai", "pratap", "banwaya")),
          "no word of the reply or the check in any log line")
    await asyncio.wait_for(sp.idle(), 8)
    check(continuity(src.played(), 150)[0] and b.counts["resumes"] == 1 and not stopped,
          "resumed; the whole reply played; ack timers untouched")
    agent.logger.removeHandler(h)
    await sp.close()


async def t_echo_then_user():
    print("18. user speaks while the echo plays: >= 2 words outside the reply -> commit (re-check on recent speech)")
    got, h = log_capture()
    echo = agent.word_tokens("Maharaja Sawai Pratap Singh")
    mixed = agent.word_tokens("Singh ne") + ["ruko", "udaipur", "batao"]   # 2 of 5 in the reply: 40 %
    fc = FakeCheck([echo, mixed], delay=0.2)
    sp, src, msgs, b, stopped = await barge_setup(length=4.0, text=R0, check=fc, echo_match=0.6)
    b.start(1.0)
    keep = await drive(b, 2.2, -22)
    check(keep and b.counts["commits"] == 1 and fc.calls == 2, "committed on the second check", (b.counts, fc.calls))
    check(fc.pcm_s[0] > 1.0 and fc.pcm_s[1] <= agent.BARGE_IN_ECHO_WINDOW_S + 0.01,
          f"the re-check after an echo uses only the last {agent.BARGE_IN_ECHO_WINDOW_S} s", fc.pcm_s)
    c2 = [l for l in got if "Sarvam check 2:" in l]
    check(c2 and "5 words (2 of them in the reply)" in c2[0] and "commit" in c2[0], "logged with counts", c2)
    agent.logger.removeHandler(h)
    await sp.close()
    print("18b. 60 % of the check's words in the reply (3 of 5) -> own echo, even with 2 other words")
    fc = FakeCheck([agent.word_tokens("Maharaja Sawai Pratap") + ["ruko", "batao"]], delay=0.1)
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, text=R0, check=fc, max_checks=1, echo_max_checks=1,
                                                    echo_match=0.6)
    b.start(1.0)
    check(not await drive(b, 0.9, -22) and b.counts["echo"] == 1, "no commit at exactly the 60 % bar", b.counts)
    await asyncio.wait_for(sp.idle(), 8)
    await sp.close()
    print("18c. the user's words, no reply text known (nothing to compare) -> commit as before")
    fc = FakeCheck([["ruko", "udaipur"]], delay=0.1)
    sp, src, msgs, b, stopped = await barge_setup(length=3.0, text="", check=fc)
    b.start(1.0)
    check(await drive(b, 0.9, -22), "committed")
    await sp.close()


async def t_echo_off():
    print("17z. own-echo check OFF by default; 'off' / 0 / junk never mean 'match everything'")
    p = agent.parse_echo_match
    check(agent.BARGE_IN_ECHO_MATCH is None or "BARGE_IN_ECHO_MATCH" in __import__("os").environ,
          "code default: off (unless this shell sets BARGE_IN_ECHO_MATCH)", agent.BARGE_IN_ECHO_MATCH)
    src = open("agent.py", encoding="utf-8").read()
    check('parse_echo_match(os.getenv("BARGE_IN_ECHO_MATCH", "off"))' in src, "the code's default value is 'off'")
    check(all(p(v) is None for v in (None, "", "off", "OFF", " 0 ", "0.0", "none", "false", "no", "abc", "-0.5",
                                     "1.5", "nan")),
          "off / 0 / empty / junk / outside (0, 1] -> None (check off)")
    check(p("0.6") == 0.6 and p("1") == 1.0 and p(" 0.75 ") == 0.75, "a share in (0, 1] -> that share")
    # 3 of 5 words are the reply's (60 %, own echo when the check is on: 18b), 2 are outside -> commit when off
    heard = agent.word_tokens("Maharaja Sawai Pratap") + ["ruko", "batao"]
    for label, kw in (("default", {}), ("echo_match=0", {"echo_match": 0}), ("echo_match=None", {"echo_match": None})):
        got, h = log_capture()
        fc = FakeCheck([heard], delay=0.1)
        sp, src_, msgs, b, stopped = await barge_setup(length=3.0, text=R0, check=fc, max_checks=1, **kw)
        b.start(1.0)
        keep = await drive(b, 0.9, -22)
        check(b.echo_match is None and keep and b.counts["commits"] == 1 and b.counts["echo"] == 0
              and not any("own echo" in l for l in got),
              f"{label}: off -> the 18b case commits on its 2 outside words (no 'own echo' line)", b.counts)
        agent.logger.removeHandler(h)
        await sp.close()
    print("17y. check off, Sarvam hears only the reply's own words -> still no commit (0 words outside the reply)")
    got, h = log_capture()
    fc = FakeCheck([agent.word_tokens("Maharaja Sawai Pratap Singh ne banwaya")], delay=0.1)
    sp, src_, msgs, b, stopped = await barge_setup(length=3.0, text=R0, check=fc, max_checks=1)
    b.start(1.0)
    keep = await drive(b, 0.9, -22)
    line = [l for l in got if "Sarvam check 1:" in l]
    check(not keep and b.counts["commits"] == 0 and line and "6 words (6 of them in the reply)" in line[0]
          and "fewer than 2" in line[0], "not committed by the commit rule itself", line)
    agent.logger.removeHandler(h)
    await asyncio.wait_for(sp.idle(), 8)
    await sp.close()


async def t_slow_check():
    print("19. the live log: check 2 takes 1.0 s and is still running when the resume is due -> stay silent, commit")
    timed = []
    got, h = log_capture(timed)
    fc = FakeCheck([1, 3], delays=[0.25, 1.0])
    sp, src, msgs, b, stopped = await barge_setup(length=5.0, check=fc)
    b.start(1.0)
    keep = await drive(b, 2.4, -22)
    t_pause = next(t for t, l in timed if "barge-in: pause" in l)
    t_commit = next((t for t, l in timed if "COMMIT" in l), None)
    check(keep and t_commit is not None, "committed by check 2")
    check(b.counts["resumes"] == 0, "never resumed (the old code resumed at 1.5 s, then cut 0.3 s later)", b.counts)
    check(any("still running: waiting" in l for l in got), "logged: resume due, check still running, waiting")
    pushed = [t for t, _ in src.captured if t_pause + 0.01 < t < t_commit]
    check(not pushed, f"silent from the pause to the commit ({t_commit - t_pause:.2f} s): no frame pushed", len(pushed))
    check(1.5 < t_commit - t_pause < 2.2, f"the commit came {t_commit - t_pause:.2f} s after the pause (check 2's end)")
    agent.logger.removeHandler(h)
    await sp.close()


async def t_hung_check():
    print("20. a check that hangs: resume after the bound (resume 1.5 s + wait at most 2.0 s)")
    timed = []
    got, h = log_capture(timed)
    fc = FakeCheck([5], delays=[float("inf")])
    sp, src, msgs, b, stopped = await barge_setup(length=5.0, check=fc, max_checks=1)
    b.start(1.0)
    task = asyncio.ensure_future(drive(b, 0.9, -22))
    await wait_for(lambda: any("resume after" in l for l in got), 6)
    t_pause = next(t for t, l in timed if "barge-in: pause" in l)
    t_res = next(t for t, l in timed if "resume after" in l)
    check(3.4 <= t_res - t_pause <= 3.7, f"resumed {t_res - t_pause:.2f} s after the pause (1.5 + 2.0)")
    check(any("resuming anyway" in l for l in got), "logged: still running after 2.0 s, resuming anyway")
    keep = await task
    check(not keep, "the hung check never commits; the speech is ignored")
    await asyncio.wait_for(sp.idle(), 10)
    check(continuity(src.played(), 250)[0], "the whole reply played after the resume")
    agent.logger.removeHandler(h)
    for t in list(b.tasks):
        t.cancel()
    await sp.close()


async def t_on_interrupted():
    print("21. stage 3: interrupt() reports each cut / dropped reply (rid, played_ms, total_ms, received_ms)")
    got = []
    sp, src, msgs = await ramp_speaker(3.0)
    sp.on_interrupted = lambda *a: got.append(a)
    sp.say("utt-300", "first reply", "hi-IN", time.perf_counter())
    sp.say("utt-301", "second reply", "hi-IN", time.perf_counter())
    await wait_for(lambda: src.captured)
    await asyncio.sleep(0.8)
    check(sp.current_text() == "first reply", "current_text() while playing")
    r = await sp.interrupt()
    check(len(got) == 2 and got[0][0] == "utt-300" and got[0][1] == r["played_ms"] and got[1] == ("utt-301", 0, None, None),
          "cut reply: its played_ms; dropped reply: 0", got)
    check(got[0][3] is not None and got[0][3] >= got[0][1], "received_ms (audio arrived) >= played_ms", got[0])
    await sp.close()
    print("21b. an ack cut by interrupt() is not reported (not in memory)")
    got.clear()
    src2 = PlaySrc()

    async def pub(topic, data):
        pass
    sp = agent.Speaker(src2, pub, agent.SessionStats(), streaming=True, open_stream=stream_factory(),
                       on_interrupted=lambda *a: got.append(a))
    sp.ack("utt-302", (1000).to_bytes(2, "little", signed=True) * 14400, RATE, time.perf_counter(), "Ek second.")
    await wait_for(lambda: src2.captured)
    check(sp.current_text() == "Ek second.", "current_text() = the ack's text while it plays")
    await sp.interrupt()
    check(not got, "no report for an ack", got)
    await sp.close()
    print("21c. a reply that played to the end is not reported (stays in memory in full)")
    got.clear()
    sp, src, msgs = await ramp_speaker(0.4)
    sp.on_interrupted = lambda *a: got.append(a)
    sp.say("utt-303", "short", "hi-IN", time.perf_counter())
    await asyncio.wait_for(sp.idle(), 4)
    check(not got and of(msgs, "reply_audio_done", "utt-303") and await sp.interrupt() is None,
          "played out: no report; interrupt() afterwards does nothing")
    await sp.close()


def t_default_off():
    print("15. BARGE_IN defaults to 0 in the code (the speak guard path); backend/.env can turn it on")
    import os
    import re
    src = open("agent.py", encoding="utf-8").read()
    check('BARGE_IN = os.getenv("BARGE_IN", "0") == "1"' in src, "code default: BARGE_IN off unless the value is 1")
    check("ignore=speaker.guarded" in src and "barge = BargeIn(speaker, turns.stop_acks, budget=budget) if BARGE_IN else None" in src,
          "wiring: guard when barge is None; BargeIn only with BARGE_IN=1")
    check("headphones recommended; with speakers keep BARGE_IN=0 \"\n                    \"unless browser echo cancellation is verified" in src,
          "the barge-in ON startup line says: headphones recommended; with speakers keep BARGE_IN=0 ...")
    env_line = [l for l in open("../.env", encoding="utf-8").read().splitlines() if re.match(r"\s*BARGE_IN\s*=", l)]         if os.path.exists("../.env") else []
    print(f"     note: backend/.env {'sets BARGE_IN' if env_line else 'has no BARGE_IN line'}; "
          f"this run: agent.BARGE_IN = {agent.BARGE_IN}")


async def main():
    await t_cut_playing()
    await t_complete_stream_total()
    await t_before_first_audio()
    await t_ack()
    await t_nothing()
    await t_rest()
    await t_stop_acks()
    await t_real_source()
    await t_pause_resume_exact()
    await t_pause_in_drain()
    await t_interrupt_while_paused()
    await t_pause_edges()
    await t_ack_pause()
    await t_barge_commit()
    await t_barge_resume()
    await t_barge_quiet()
    await t_barge_short()
    await t_barge_cap()
    await t_barge_recheck_and_wait()
    await t_barge_not_speaking()
    t_tokens()
    await t_echo()
    await t_echo_then_user()
    await t_echo_off()
    await t_slow_check()
    await t_hung_check()
    await t_on_interrupted()
    t_default_off()
    print("ALL PASS" if not fails else f"{fails} FAILED")
    return fails


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
