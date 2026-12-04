"""Step 7 stage 1: Speaker.interrupt() and BrainTurns.stop_acks(). Offline, no network.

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


async def main():
    await t_cut_playing()
    await t_complete_stream_total()
    await t_before_first_audio()
    await t_ack()
    await t_nothing()
    await t_rest()
    await t_stop_acks()
    await t_real_source()
    print("ALL PASS" if not fails else f"{fails} FAILED")
    return fails


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
