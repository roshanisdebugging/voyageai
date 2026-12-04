"""Step 9 phase A, agent side. Offline: no network, no LiveKit server, no Sarvam, no backend.

 6. privacy: the transcript log line without words (VOICE_LOG_TRANSCRIPTS, default off); the privacy startup line; the
    canary (a unique phrase through the fake STT, brain and TTS: no log record, stdout or stderr has it).

Run from backend/livekit_voice with the agent venv:  .venv/Scripts/python test_agent_hardening.py
Fakes are the ones of test_barge_in.py (a real-time audio source, Sarvam streams, a fake brain).
"""
import asyncio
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


async def main():
    await t_privacy()
    print("ALL PASS" if not fails else f"{fails} FAILED")
    return fails


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
