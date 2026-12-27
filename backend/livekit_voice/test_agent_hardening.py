"""Step 9 phase A, agent side. Offline: no network, no LiveKit server, no Sarvam, no backend.

 6. privacy: the transcript log line without words (VOICE_LOG_TRANSCRIPTS, default off); the privacy startup line; the
    canary (a unique phrase through the fake STT, brain and TTS: no log record, stdout or stderr has it).
 3. context: a turn with no / partial page context still completes.
 5. the session STT cap (VOICE_STT_PER_MIN), 7. the structured logs (voice_turn / voice_session).
 8. VOICE_DEBUG_STORE: the recording and the STT / TTS failures go to the backend only while it is on.
 4. failures (agent rows): STT down, backend down, LLM down, other brain errors, the line language, a LiveKit
    reconnect (LeaveGrace), Speaker.line. The page rows (agent crash, TTS down, agent not running) are in
    frontend/tests/liveKitMessages.test.mjs.

Run from backend/livekit_voice with the agent venv:  .venv/Scripts/python test_agent_hardening.py
Fakes are the ones of test_barge_in.py (a real-time audio source, Sarvam streams, a fake brain).
"""
import asyncio
import base64
import contextlib
import io
import json
import logging
import os
import sys
import time

sys.path.insert(0, ".")
import test_barge_in as tb  # noqa: E402  (its fakes; importing it runs no test)
import agent  # noqa: E402

fails = 0


def check(cond, msg, detail=""):
    global fails
    fails += 0 if cond else 1
    print(("  PASS " if cond else "  FAIL ") + msg + (f"  [{detail}]" if detail and not cond else ""))


class Grab(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.lines = []

    def emit(self, r):
        self.lines.append(logging.Formatter("%(message)s").format(r))


@contextlib.contextmanager
def capture_all():
    """Every logger at DEBUG (non-propagating ones too) + stdout / stderr. Yields (grab, out, err)."""
    grab, out, err = Grab(), io.StringIO(), io.StringIO()
    root = logging.getLogger()
    saved = [(root, root.level)]
    root.addHandler(grab)
    root.setLevel(logging.DEBUG)
    extra = []
    for name in list(logging.root.manager.loggerDict):
        lg = logging.getLogger(name)
        saved.append((lg, lg.level))
        lg.setLevel(logging.DEBUG)
        if not lg.propagate:
            lg.addHandler(grab)
            extra.append(lg)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            yield grab, out, err
    finally:
        root.removeHandler(grab)
        for lg in extra:
            lg.removeHandler(grab)
        for lg, level in saved:
            lg.setLevel(level)


def fake_stt(text, language="hi-IN", error=None, seconds=0.31):
    async def transcribe(pcm, providers=None):
        transcribe.calls += 1
        return {"sarvam": {"text": "" if error else text, "language": None if error else language,
                           "seconds": None if error else seconds, "error": error, "echo": False}}
    transcribe.calls = 0
    return transcribe


def brain_reply(text, tts_language="hi-IN", **reply):
    async def call(payload):
        call.payloads.append(payload)
        return {"ok": True, "brain_ms": 40, "pre_ms": 5, "tts_language": tts_language,
                "reply": {"reply_text": text, "ui_actions": [], "action": "answer", **reply}}
    call.payloads = []
    return call


PCM_1S = b"\x10\x00" * 16000   # 1 s of 16 kHz mono audio (the fake STT never looks at it)
CANARY = "Zubrovka Quillfeather Marmalade"
CANARY_WORDS = [w.lower() for w in CANARY.split()]


def leaked(text):
    low = (text or "").lower()
    return [w for w in CANARY_WORDS if w in low]


async def one_turn(stt, brain, stream_kw=None):
    """speech ended -> transcribe_and_send (fake STT) -> BrainTurns (fake brain) -> Speaker (fake TTS stream),
    until the reply has played. Returns (stats, page messages, speaker)."""
    msgs = []

    async def publish(topic, data):
        msgs.append((topic, json.loads(data)))
    stats = agent.SessionStats()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(**(stream_kw or {"length": 0.4})))
    turns = agent.BrainTurns(brain, publish, stats, "usr_test", None, conversation_id="voice-test", speak=sp.say)
    saved = agent.transcribe_both
    agent.transcribe_both = stt
    try:
        ended = time.perf_counter()
        slot = turns.reserve(ended, False)
        await agent.transcribe_and_send("utt-001", PCM_1S, ended, stats, agent.UtteranceSaver(None), publish, slot,
                                        turns)
        await asyncio.wait_for(sp.idle(), 8)
    finally:
        agent.transcribe_both = saved
    return stats, msgs, sp


async def t_privacy():
    print("6a. VOICE_LOG_TRANSCRIPTS: default off in the code; off -> the transcript line has no words")
    src = open("agent.py", encoding="utf-8").read()
    check('LOG_TRANSCRIPTS = os.getenv("VOICE_LOG_TRANSCRIPTS", "0") == "1"' in src, "code default: off unless 1")
    agent.LOG_TRANSCRIPTS = False
    with capture_all() as (grab, out, err):
        stats, msgs, sp = await one_turn(fake_stt(f"Mujhe {CANARY} ke baare mein batao"),
                                         brain_reply(f"Aapne kaha {CANARY}. Theek hai."))
        await sp.close()
    line = [l for l in grab.lines if l.startswith("utt-001 sarvam")]
    said = f"Mujhe {CANARY} ke baare mein batao"
    check(line and f"sarvam -> {len(said)} chars, hi-IN (0.31 s)" in line[0], "the line: length, language, seconds", line)
    check([t for t, m in msgs if m.get("type") == "transcript"] and any(CANARY in json.dumps(m) for _, m in msgs),
          "the page still gets the words (transcript + reply messages)")
    print("6b. canary: a unique phrase through the fake STT, brain and TTS -> in no log record, stdout or stderr")
    hits = [l[:120] for l in grab.lines if leaked(l)]
    check(len(grab.lines) >= 3 and not hits, f"{len(grab.lines)} log records (all loggers, DEBUG and up): none has it",
          hits[:3])
    check(not leaked(out.getvalue()) and not leaked(err.getvalue()), "stdout / stderr: none has it")
    print("6c. VOICE_LOG_TRANSCRIPTS=1 -> the words are in the transcript line (the setting works; the capture works)")
    agent.LOG_TRANSCRIPTS = True
    try:
        with capture_all() as (grab, out, err):
            _, _, sp = await one_turn(fake_stt(f"Mujhe {CANARY} ke baare mein batao"), brain_reply("Theek hai."))
            await sp.close()
    finally:
        agent.LOG_TRANSCRIPTS = False
    line = [l for l in grab.lines if l.startswith("utt-001 sarvam")]
    check(line and CANARY in line[0], "on: the transcript line shows the words", line)
    check(not [l for l in grab.lines if leaked(l) and not l.startswith("utt-001 sarvam")],
          "on: still only that one line has them")
    print("6d. the privacy line: each part reflects the real value")
    keep = {k: os.environ.get(k) for k in ("STT_COMPARE", "VOICE_DEBUG_STORE", "VOICE_DEBUG_DATABASE_URL")}
    saved = (agent.DEBUG_WAV, agent.BARGE_IN, agent.LOG_TRANSCRIPTS)
    try:
        for k in keep:
            os.environ.pop(k, None)
        agent.DEBUG_WAV = agent.BARGE_IN = agent.LOG_TRANSCRIPTS = False
        check(agent.privacy_line() == "privacy: debug wav off, stt compare off, barge-in off, transcripts in log off, "
              "debug store off", "all off", agent.privacy_line())
        agent.DEBUG_WAV = agent.BARGE_IN = agent.LOG_TRANSCRIPTS = True
        os.environ.update(STT_COMPARE="1", VOICE_DEBUG_STORE="true", VOICE_DEBUG_DATABASE_URL="postgresql://x")
        check(agent.privacy_line() == "privacy: debug wav on, stt compare on, barge-in on, transcripts in log on, "
              "debug store on", "all on", agent.privacy_line())
        os.environ.pop("VOICE_DEBUG_DATABASE_URL")
        check("debug store off" in agent.privacy_line(), "debug store: true without a database URL -> off (the "
              "backend's rule)")
    finally:
        agent.DEBUG_WAV, agent.BARGE_IN, agent.LOG_TRANSCRIPTS = saved
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    check("print(privacy_line(), flush=True)" in src and 'logger.info("session %s %s", room_name, privacy_line())' in src,
          "printed at worker start and logged at every session start")


async def turn_with_context(context_fn, trip_id="trip_from_token"):
    msgs = []

    async def publish(topic, data):
        msgs.append((topic, json.loads(data)))
    stats = agent.SessionStats()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(length=0.3))
    brain = brain_reply("Theek hai.")
    turns = agent.BrainTurns(brain, publish, stats, "usr_test", trip_id, conversation_id="voice-test", speak=sp.say,
                             context=context_fn)
    slot = turns.reserve(time.perf_counter(), False)
    await turns.handle(slot, "utt-001", "aaj ka plan batao", "hi-IN", 1200, time.perf_counter())
    await asyncio.wait_for(sp.idle(), 8)
    await sp.close()
    return brain.payloads, msgs


async def t_context():
    print("3a. a turn before any voice_context message: the token's trip only, the rest empty; the turn completes")
    page = agent.PageContext("trip_from_token")
    payloads, msgs = await turn_with_context(page.snapshot)
    p = payloads[0] if payloads else {}
    check(p.get("trip_id") == "trip_from_token" and all(p.get(k) is None for k in
          ("screen", "location", "screen_place", "voice_language")), "payload: token trip, nothing else", p)
    check([m for _, m in msgs if m.get("type") == "reply_meta"] and [m for _, m in msgs
                                                                     if m.get("type") == "reply_audio_done"],
          "reply sent and spoken")
    print("3b. no context source at all (context=None): the token's trip, no context keys; the turn completes")
    payloads, msgs = await turn_with_context(None)
    p = payloads[0] if payloads else {}
    check(p.get("trip_id") == "trip_from_token" and "screen" not in p and "location" not in p, "payload", p)
    check([m for _, m in msgs if m.get("type") == "reply_audio_done"], "reply spoken")
    print("3c. no trip in the token and no context: trip None; the turn completes")
    payloads, msgs = await turn_with_context(agent.PageContext(None).snapshot, trip_id=None)
    check(payloads and payloads[0].get("trip_id") is None and [m for _, m in msgs if m.get("type") == "reply_meta"],
          "trip None, reply sent", payloads)
    print("3d. a partial voice_context (only the language) and a bad location: the rest empty, nothing breaks")
    msg = agent.parse_page_message(json.dumps({"type": "voice_context", "voice_language": "bn",
                                               "location": {"lat": "x", "lng": 1}}).encode())
    page = agent.PageContext("trip_from_token")
    page.update(msg)
    payloads, _ = await turn_with_context(page.snapshot)
    p = payloads[0] if payloads else {}
    check(p.get("voice_language") == "bn" and p.get("location") is None and p.get("trip_id") is None and
          p.get("screen") is None, "language kept; bad location dropped; the page sent no trip -> none", p)
    print("3e. the ack language with no context: from the STT language (hi-IN -> hi, en-US -> en, none -> hi)")
    t = agent.BrainTurns(brain_reply("x"), None, agent.SessionStats(), "u", None, conversation_id="c")
    check((t._ack_language("hi-IN", None), t._ack_language("en-US", None), t._ack_language(None, None),
           t._ack_language(None, {"voice_language": None})) == ("hi", "en", "hi", "hi"), "ack language fallbacks")


LINE_PCM = (1234).to_bytes(2, "little", signed=True) * int(tb.RATE * 0.3)   # 0.3 s "pre-made line"


class FakeHealthIO:
    """Health's line / end callbacks, recorded."""
    def __init__(self, have_files=True):
        self.lines, self.ends, self.have_files = [], [], have_files

    def line(self, rid, name, lang):
        self.lines.append((rid, name, lang))
        return self.have_files

    def end(self, reason):
        self.ends.append(reason)


def raising_brain(*codes):
    """Raises BrainError(code) for each code in turn (None = answer "Theek hai.")."""
    seq = list(codes)

    async def call(payload):
        call.payloads.append(payload)
        code = seq.pop(0) if seq else None
        if code is None:
            return {"ok": True, "brain_ms": 40, "pre_ms": 5, "tts_language": "hi-IN",
                    "reply": {"reply_text": "Theek hai.", "ui_actions": [], "action": "answer"}}
        if isinstance(code, dict):   # a reply with an error_code (the LLM failed inside the backend)
            return {"ok": True, "brain_ms": 40, "pre_ms": 5, "tts_language": "hi-IN", "reply": code}
        raise agent.brain_client.BrainError(code)
    call.payloads = []
    return call


async def run_turns(brain, n, health, context=None):
    """n brain turns through a real Speaker (fake TTS stream) with `health`. Returns (msgs, speaker, streams made)."""
    msgs = []

    async def publish(topic, data):
        msgs.append((topic, json.loads(data)))
    stats = agent.SessionStats()
    tb.Stream.made.clear()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(length=0.3))
    turns = agent.BrainTurns(brain, publish, stats, "usr_test", None, conversation_id="voice-test", speak=sp.say,
                             context=context, health=health)
    for i in range(n):
        slot = turns.reserve(time.perf_counter(), False)
        await turns.handle(slot, f"utt-{i:03d}", "aaj ka plan batao", "hi-IN", 1200, time.perf_counter())
        await asyncio.wait_for(sp.idle(), 8)
    streams = len(tb.Stream.made)
    await sp.close()
    return msgs, sp, streams


async def t_failures():
    print("4a. STT down: line on the 1st failure in a row, none on the 2nd, the session ends (stt_down) on the 3rd")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end)
    r = [h.stt("u1", False), h.stt("u2", False)]
    check(r == ["line", None] and io_.lines == [("u1", "stt_failed", "hi")] and not io_.ends, "1st: line; 2nd: quiet",
          (r, io_.lines, io_.ends))
    h.stt("u3", True, "en-IN")   # a success resets the count
    r = [h.stt("u4", False), h.stt("u5", False), h.stt("u6", False)]
    check(r == ["line", None, "end"] and io_.ends == ["stt_down"], "a success resets; 3 in a row -> end stt_down",
          (r, io_.ends))
    check(io_.lines[-1] == ("u4", "stt_failed", "en"), "the line in the last STT language (en)", io_.lines)
    check(h.stt("u7", False) == "end" and io_.ends == ["stt_down"], "ends once only", io_.ends)
    print("4a'. through transcribe_and_send: a Sarvam error calls Health; the line really plays (Speaker.line)")
    msgs = []

    async def publish(topic, data):
        msgs.append((topic, json.loads(data)))
    stats = agent.SessionStats()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(length=0.3))
    h = agent.Health(lambda rid, name, lang: sp.line(rid, LINE_PCM, tb.RATE, name), lambda reason: None)
    turns = agent.BrainTurns(brain_reply("x"), publish, stats, "usr_test", None, conversation_id="c", speak=sp.say)
    saved = agent.transcribe_both
    agent.transcribe_both = fake_stt("", error="http_503")
    try:
        slot = turns.reserve(time.perf_counter(), False)
        await agent.transcribe_and_send("utt-001", PCM_1S, time.perf_counter(), stats, agent.UtteranceSaver(None),
                                        publish, slot, turns, on_stt=h.stt)
        await asyncio.wait_for(sp.idle(), 8)
    finally:
        agent.transcribe_both = saved
    await sp.close()
    check(stats.lines_played == 1 and h.stt_streak == 1, "one line played, streak 1", (stats.lines_played, h.stt_streak))
    check(not [m for _, m in msgs if m.get("type") == "reply_meta"], "no brain turn for the failed transcript")

    print("4b. backend down: the line each time, the session ends after 2 unreachable in a row (backend_down)")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end)
    msgs, sp, streams = await run_turns(raising_brain("backend_unreachable:ConnectionError", None,
                                                      "timeout", "http_502"), 4, h)
    errors = [m for _, m in msgs if m.get("type") == "error"]
    check(len(errors) == 3 and [e["code"] for e in errors] == ["backend_unreachable:ConnectionError", "timeout",
                                                                "http_502"], "the page gets each error", errors)
    check([n for _, n, _ in io_.lines] == ["backend_failed", "backend_failed"] and io_.ends == ["backend_down"],
          "line, (success resets), line, then end on the 2nd in a row", (io_.lines, io_.ends))
    check(streams == 1, "the one successful reply was spoken (TTS), none for the failures", streams)
    print("4b'. a refusal-type brain error (http_403, brain_failed): the line, never an end")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end)
    await run_turns(raising_brain("http_403", "brain_failed", "http_403"), 3, h)
    check(len(io_.lines) == 3 and not io_.ends, "3 lines, no end", (io_.lines, io_.ends))
    print("4b''. rate_limited / demo_limit (END_SESSION_CODES): left to on_brain_error, Health does nothing")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end)
    await run_turns(raising_brain("rate_limited"), 1, h)
    check(not io_.lines and not io_.ends, "no line, no end from Health", (io_.lines, io_.ends))
    check([agent.backend_down_code(c) for c in ("backend_unreachable:X", "timeout", "http_500", "http_503",
                                                "http_403", "http_5000", "brain_failed")] ==
          [True, True, True, True, False, False, False], "backend_down_code")

    print("4c. LLM down: the brain answers with reply.error_code -> the line INSTEAD of TTS; 2 in a row -> llm_down")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end)
    llm = {"reply_text": "Abhi jawab nahi de paa raha, thodi der baad phir try karein.", "ui_actions": [],
           "action": "answer", "error_code": "llm_error"}
    msgs, sp, streams = await run_turns(raising_brain(llm, None, dict(llm, error_code="llm_transient_twice"),
                                                      dict(llm, error_code="rate_limited")), 4, h)
    metas = [m for _, m in msgs if m.get("type") == "reply_meta"]
    check(len(metas) == 4 and metas[0].get("error_code") == "llm_error", "the page gets every reply_meta (text shown)",
          len(metas))
    check(streams == 1, "only the good reply was spoken by TTS; the LLM failures got the line", streams)
    check([n for _, n, _ in io_.lines] == ["backend_failed", "backend_failed"] and io_.ends == ["llm_down"],
          "line, (success resets), line, then end on the 2nd in a row", (io_.lines, io_.ends))
    print("4c'. LLM failure with no line file: the brain's text is spoken by TTS (nothing silent)")
    io_ = FakeHealthIO(have_files=False)
    h = agent.Health(io_.line, io_.end)
    _, _, streams = await run_turns(raising_brain(llm), 1, h)
    check(streams == 1 and io_.lines, "TTS spoke the reply", streams)

    print("4d. the line language: the page's voice_language, else the STT language, else the last, else hi")
    io_ = FakeHealthIO()
    h = agent.Health(io_.line, io_.end, context=lambda: {"voice_language": "bn"})
    h.stt("a", False, None)
    h2 = agent.Health(io_.line, io_.end, context=lambda: {})
    h2.brain_error("b", "timeout", "en-US")
    h2.brain_error("c", "http_403", None)
    h3 = agent.Health(io_.line, io_.end)
    h3.stt("d", False)
    check([l for _, _, l in io_.lines] == ["bn", "en", "en", "hi"], "bn (page), en (STT), en (last), hi (default)",
          io_.lines)

    print("4e. Speaker.line: queued even behind a reply (an ack would be refused), plays in full, no ack stats")
    sp, msgs = await tb.make(length=0.5)
    sp.say("r1", "jawab", "hi-IN", time.perf_counter())
    check(not sp.ack("a1", LINE_PCM, tb.RATE, time.perf_counter(), "ack") and
          sp.line("l1", LINE_PCM, tb.RATE, "line"), "ack refused while busy; line queued")
    t0 = time.perf_counter()
    await asyncio.wait_for(sp.idle(), 8)
    check(sp.stats.lines_played == 1 and not sp.stats.ack_after_s and sp.stats.acks_cut == 0,
          "line played, no ack stats", (sp.stats.lines_played, sp.stats.ack_after_s))
    check(time.perf_counter() - t0 >= 0.75, "the reply (0.5 s) then the whole line (0.3 s)",
          round(time.perf_counter() - t0, 2))
    await sp.close()

    print("4f. a LiveKit reconnect does not end the session (LeaveGrace)")
    DR = agent.rtc.DisconnectReason
    left = {"n": 0}
    shut = []
    g = agent.LeaveGrace(lambda: left["n"], shut.append, grace_s=0.3)
    g.left(int(DR.SIGNAL_CLOSE))
    await asyncio.sleep(0.1)
    left["n"] = 1
    g.joined()
    await asyncio.sleep(0.4)
    check(not shut, "dropped (signal closed), back within the grace: the session goes on", shut)
    left["n"] = 0
    g.left(int(getattr(DR, "UNKNOWN_REASON", 0)))
    await asyncio.sleep(0.15)
    check(not shut, "unknown reason: still waiting", shut)
    await asyncio.sleep(0.3)
    check(shut == ["user left (no reconnect)"], "not back after the grace: ends", shut)
    shut.clear()
    g.left(int(DR.CLIENT_INITIATED))
    check(shut == ["user left"], "hung up (CLIENT_INITIATED): ends at once", shut)
    shut.clear()
    left["n"] = 1
    g.left(int(DR.SIGNAL_CLOSE))
    await asyncio.sleep(0.4)
    check(not shut, "the reconnected participant joined BEFORE the old one left: nothing to do", shut)
    left["n"] = 0
    g.left(None)
    g.cancel()
    await asyncio.sleep(0.4)
    check(not shut, "cancel() (session shutting down) stops the wait", shut)
    check(agent.RECONNECT_GRACE_S == float(os.getenv("VOICE_RECONNECT_GRACE_S", "20")), "grace from "
          "VOICE_RECONNECT_GRACE_S (default 20 s)")
    src = open("agent.py", encoding="utf-8").read()
    check('ctx.room.on("participant_connected", on_participant_joined)' in src and
          "grace.left(getattr(p, \"disconnect_reason\", None))" in src, "wired in the entrypoint")


async def t_stt_cap():
    print("5a. the session STT cap: VOICE_STT_PER_MIN parsing (default 20; no 'off')")
    check([agent._per_min(v) for v in (None, "", "0", "-3", "abc", "1", "35", " 7 ")] == [20, 20, 20, 20, 20, 1, 35, 7],
          "None/''/0/-3/abc -> 20; 1, 35, ' 7 ' kept")
    check(agent.STT_PER_MIN == agent._per_min(os.getenv("VOICE_STT_PER_MIN")), "STT_PER_MIN from the setting")
    print("5b. SttBudget: 60 s sliding window, utterances and barge-in checks share it, on_exceeded once")
    clock = {"t": 0.0}
    hit = []
    b = agent.SttBudget(3, on_exceeded=lambda: hit.append(clock["t"]), now=lambda: clock["t"])
    got = [b.take("utterance"), b.take("barge"), b.take("utterance"), b.take("utterance"), b.take("barge")]
    check(got == [True, True, True, False, False] and hit == [0.0] and b.refused == 2,
          "3 allowed, then refused; on_exceeded called once", (got, hit, b.refused))
    check(b.calls == {"utterance": 2, "barge": 1}, "calls counted by kind (refused ones not)", b.calls)
    clock["t"] = 60.5
    check(b.take() and b.used() == 1, "a minute later the window has room again")
    print("5c. BargeIn: a check refused by the session cap is skipped (no Sarvam call) and counted as capped")
    fc = tb.FakeCheck([1, 1, 1], delay=0.05)
    budget = agent.SttBudget(1)
    sp, src, msgs, bi, stopped = await tb.barge_setup(length=8.0, check=fc, resume_s=0.2, max_checks=1, budget=budget)
    for _ in range(2):
        bi.start(1.0)
        await tb.drive(bi, 0.7, -20)
        await asyncio.sleep(0.25)
    check(fc.calls == 1 and bi.counts["capped"] == 1 and budget.calls["barge"] == 1 and budget.refused == 1,
          "1 check, then capped by the session cap", (fc.calls, bi.counts, budget.calls))
    check(bi.counts.get("check_audio_ms", 0) > 0, "the check's audio counted (check_audio_ms)", bi.counts)
    await sp.close()
    print("5d. wired: utterances and barge-in checks take from one budget; reaching it ends with stt_limit + line")
    src_ = open("agent.py", encoding="utf-8").read()
    check('if not budget.take("utterance"):' in src_ and "BargeIn(speaker, turns.stop_acks, budget=budget)" in src_
          and 'end_session("stt_limit", line_name="stt_limit")' in src_, "entrypoint wiring")


async def t_logs():
    print("7a. voice_turn {json}: one line per turn, counts / timings / codes; the canary never appears")
    lines = []
    log = agent.TurnLog(emit=lines.append)
    msgs = []

    async def publish(topic, data):
        msgs.append((topic, json.loads(data)))
    stats = agent.SessionStats()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(length=0.4),
                       on_item_done=log.item_done)
    turns = agent.BrainTurns(brain_reply(f"Aapne kaha {CANARY}."), publish, stats, "usr_test", None,
                             conversation_id="c", speak=sp.say, turnlog=log)
    saved = agent.transcribe_both
    agent.transcribe_both = fake_stt(f"Mujhe {CANARY} batao")
    try:
        with capture_all() as (grab, out, err):
            ended = time.perf_counter()
            slot = turns.reserve(ended, False)
            await agent.transcribe_and_send("utt-001", PCM_1S, ended, stats, agent.UtteranceSaver(None), publish, slot,
                                            turns, turnlog=log)
            await asyncio.wait_for(sp.idle(), 8)
    finally:
        agent.transcribe_both = saved
    await sp.close()
    rec = json.loads(lines[0]) if lines else {}
    check(len(lines) == 1 and rec.get("outcome") == "spoken", "one spoken turn", lines)
    need = ("id", "pieces", "audio_ms", "stt_ms", "language", "brain_ms", "backend_ms", "pre_ms", "waited_ms",
            "reply_after_ms", "action", "tts_chars", "tts_audio_s", "tts_first_ms", "tts_total_ms")
    check(all(k in rec for k in need), "fields: " + ", ".join(need), sorted(rec))
    check(rec.get("audio_ms") == 1000 and rec.get("stt_ms") == 310 and rec.get("tts_chars") == len(f"Aapne kaha {CANARY}.")
          and abs(rec.get("tts_audio_s", 0) - 0.4) < 0.01, "values: 1 s audio, 310 ms STT, chars, 0.4 s TTS", rec)
    check(not leaked(lines[0]) and not [l for l in grab.lines if leaked(l)], "no words in the JSON or any log record")
    check(stats.stt_calls == 1 and abs(stats.stt_audio_s - 1.0) < 0.01 and stats.tts_calls == 1
          and stats.tts_chars == rec.get("tts_chars"), "session counters", (stats.stt_calls, stats.tts_chars))
    print("7b. the other endings: skipped, brain error, no speech, a split utterance, an ack, a dropped reply, flush")
    lines.clear()
    log = agent.TurnLog(emit=lines.append)
    stats = agent.SessionStats()
    sp = agent.Speaker(tb.Src(), publish, stats, streaming=True, open_stream=tb.stream_factory(length=0.3),
                       on_item_done=log.item_done)
    brain = raising_brain("timeout", {"reply_text": "", "ui_actions": [], "action": "navigate:map"})
    turns = agent.BrainTurns(brain, publish, stats, "usr_test", None, conversation_id="c", speak=sp.say, turnlog=log)
    for i, text in enumerate(["", "x", "y"]):
        slot = turns.reserve(time.perf_counter(), False)
        log.add(f"t-{i}", pieces=1, audio_ms=500, stt_ms=200)
        await turns.handle(slot, f"t-{i}", text, "hi-IN", 500, time.perf_counter())
    recs = {r["id"]: r for r in map(json.loads, lines)}
    check(recs.get("t-0", {}).get("outcome") == "skipped" and recs["t-0"].get("reason") == "empty_transcript",
          "empty transcript -> skipped", recs.get("t-0"))
    check(recs.get("t-1", {}).get("outcome") == "brain_error" and recs["t-1"].get("error") == "timeout",
          "brain error -> its code", recs.get("t-1"))
    check(recs.get("t-2", {}).get("outcome") == "no_speech" and recs["t-2"].get("action") == "navigate:map",
          "a reply with nothing to say -> no_speech (+ action)", recs.get("t-2"))
    log.add("p-1", pieces=1, audio_ms=400, stt_ms=100)
    log.add("p-2", pieces=1, audio_ms=600, stt_ms=150)
    log.merge(["p-1", "p-2"])
    log.add("p-2", ack=1)
    log.item_done("p-2", {"tts": "dropped", "interrupted": True})
    r = json.loads(lines[-1])
    check(r["id"] == "p-2" and r["pieces"] == 2 and r["audio_ms"] == 1000 and r["stt_ms"] == 250 and r["ack"] == 1
          and r["outcome"] == "interrupted", "split pieces summed, ack noted, dropped -> interrupted", r)
    log.add("q-1", pieces=1, audio_ms=300)
    log.flush()
    check(json.loads(lines[-1]).get("outcome") == "session_ended", "flush writes open turns at session end")
    n = len(lines)
    log.add("q-1", line=1)
    log.done("q-1", outcome="again")
    check(len(lines) == n, "a finished turn is never written twice")
    await sp.close()
    print("7c. voice_session {json}: counts, timings, codes; the barge-in checks count as STT")
    st = agent.SessionStats(audio_s=30.0, speech_s=9.5, utterances=4, stt_calls=4, stt_audio_s=9.5, tts_calls=3,
                            tts_chars=120, tts_audio_s=7.25, lines_played=1)
    st.stt_seconds["sarvam"] = [0.3, 0.5]
    st.brain_s.extend([1.0, 2.0])
    budget = agent.SttBudget(20)
    budget.refused = 2
    rec = agent.session_record(st, minutes=1.5, end_reason="stt_limit", turns=4,
                               health={"stt_failures": 1, "backend_failures": 0, "llm_failures": 0}, budget=budget,
                               barge={"checks": 3, "check_audio_ms": 2400, "commits": 1, "pauses": 2}, reconnect_waits=1)
    check(rec["stt_calls"] == 7 and rec["stt_barge_checks"] == 3 and rec["stt_audio_s"] == 11.9 and rec["stt_avg_ms"] == 400,
          "STT: 4 utterances + 3 checks, 9.5 + 2.4 s", rec)
    check(rec["end_reason"] == "stt_limit" and rec["minutes"] == 1.5 and rec["tts_chars"] == 120 and rec["lines"] == 1
          and rec["brain_avg_ms"] == 1500 and rec["barge_commits"] == 1 and rec["health_stt_failures"] == 1
          and rec["stt_cap_refused"] == 2 and rec["reconnect_waits"] == 1, "the rest", rec)
    check(all(isinstance(v, (int, float, type(None))) or k == "end_reason" for k, v in rec.items()),
          "numbers only (plus the end reason code)")
    src_ = open("agent.py", encoding="utf-8").read()
    check('logger.info("voice_session %s", json.dumps(session_record(' in src_ and "turnlog.flush()" in src_,
          "written at session end")
    print("7d. OpenAI token counts: not recorded (report only; openai_client.chat_tools returns content + tool_calls)")


async def t_heartbeat():
    print("8a. heartbeat: {'type': 'alive'} every HEARTBEAT_S while the session runs; a failed send is skipped")
    sent, state = [], {"on": True, "fail": 1}

    async def send(message):
        if state["fail"]:
            state["fail"] -= 1
            raise RuntimeError("room closing")
        sent.append(json.loads(message))
    task = asyncio.create_task(agent.heartbeat(send, lambda: state["on"], every=0.05))
    await asyncio.sleep(0.23)
    state["on"] = False
    await asyncio.wait_for(task, 1)
    check(3 <= len(sent) <= 5 and all(m == {"type": "alive"} for m in sent), "about 4 sent after 1 failed; stops "
          "when the session ends", sent)
    check(agent.HEARTBEAT_S == 5.0, "every 5 s (the page judges after 15 s)")
    src = open("agent.py", encoding="utf-8").read()
    check('spawn(heartbeat(send_alive, lambda: not ending["reason"]))' in src and
          "publish_data(message, reliable=True, topic=CONTROL_TOPIC)" in src, "wired on voice_control")


async def t_debug_store():
    print("8. VOICE_DEBUG_STORE: what the agent sends the backend for its test-only store")
    keep = {k: os.environ.get(k) for k in ("VOICE_DEBUG_STORE", "VOICE_DEBUG_DATABASE_URL")}
    payloads, reports = [], []

    async def brain(payload):
        payloads.append(payload)
        return {"ok": True, "brain_ms": 1, "pre_ms": 1, "reply": {"reply_text": "", "ui_actions": [], "action": "reply"}}

    async def publish(topic, data):
        pass

    async def stt_down(pcm, pin=None):
        return {"sarvam": {"text": "", "language": None, "seconds": None, "error": "http_500", "echo": False}}

    async def run(stt, split=False):
        payloads.clear(), reports.clear()
        turns = agent.BrainTurns(brain, publish, agent.SessionStats(), "usr_test", None, conversation_id="voice-test")
        agent.transcribe_both = stt
        ended = time.perf_counter()
        slots = [turns.reserve(ended, True), turns.reserve(ended, False)] if split else [turns.reserve(ended, False)]
        await asyncio.gather(*(agent.transcribe_and_send(f"utt-{i:03d}", PCM_1S, ended, turns.stats,
                                                         agent.UtteranceSaver(None), publish, slot, turns)
                               for i, slot in enumerate(slots, 1)))
        turns.debug_report("utt-009", "tts", "http_429")
        await asyncio.gather(*list(turns.tasks))
        return turns
    saved = agent.transcribe_both, agent.brain_client.debug_failure
    agent.brain_client.debug_failure = reports.append
    try:
        for k in keep:
            os.environ.pop(k, None)
        await run(fake_stt("map kholo"))
        check(len(payloads) == 1 and not [k for k in payloads[0] if k.startswith("debug_")] and not reports,
              "off: no recording and no failure report leaves the agent", (list(payloads[0]), reports))
        await run(stt_down)
        check(not reports, "off: a failed STT isn't reported either")
        os.environ.update(VOICE_DEBUG_STORE="true", VOICE_DEBUG_DATABASE_URL="postgresql://x")
        turns = await run(fake_stt("map kholo"))
        p = payloads[0]
        check(base64.b64decode(p["debug_audio_b64"]) == PCM_1S and p["debug_stt_ms"] == 310 and p["debug_stt_model"]
              and p["debug_before_ms"] >= 0, "on: the turn carries its recording and timings")
        check(not turns.debug_pieces, "on: no recording is kept in memory after its turn")
        turns = await run(fake_stt("map kholo"), split=True)
        check(len(payloads) == 1 and base64.b64decode(payloads[0]["debug_audio_b64"]) == PCM_1S * 2
              and not turns.debug_pieces, "on: a split utterance sends both pieces joined")
        await run(stt_down)
        stt = [r for r in reports if r["stage"] == "stt"]
        check(not payloads and len(stt) == 1 and stt[0]["detail"] == "http_500"
              and base64.b64decode(stt[0]["audio_b64"]) == PCM_1S, "on: a failed STT is reported with its recording")
        tts = [r for r in reports if r["stage"] == "tts"]
        check(len(tts) == 1 and tts[0]["detail"] == "http_429" and "audio_b64" not in tts[0], "on: a TTS failure is reported")
        os.environ.pop("VOICE_DEBUG_DATABASE_URL")
        await run(stt_down)
        check(len(reports) == 2 and not any("audio_b64" in r for r in reports),
              "on without a database: failures only (voice_errors.md), no recordings")
    finally:
        agent.transcribe_both, agent.brain_client.debug_failure = saved
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


async def main():
    await t_privacy()
    await t_context()
    await t_failures()
    await t_stt_cap()
    await t_logs()
    await t_heartbeat()
    await t_debug_store()
    print("ALL PASS" if not fails else f"{fails} FAILED")
    return fails


if __name__ == "__main__":
    if agent.ECHO_MODE is not None:   # read from the shell or backend/.env when agent was imported
        print(f"SKIPPED: VOICE_ECHO_MODE=1 (ECHO_MODE={agent.ECHO_MODE}) turns the brain off, and these checks run "
              "the brain path. Run with VOICE_ECHO_MODE=0 to test it.")
        sys.exit(0)
    sys.exit(1 if asyncio.run(main()) else 0)
