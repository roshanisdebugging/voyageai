"""The worker's side of short yes / no answers. Offline: a fake VAD stream and a fake brain.

Run from backend/livekit_voice with the agent venv:  .venv/Scripts/python test_short_answers.py
"""
import asyncio
import json
import sys
from types import SimpleNamespace

sys.path.insert(0, ".")
import agent  # noqa: E402

fails = 0


def check(cond, msg, detail=""):
    global fails
    fails += 0 if cond else 1
    print(("  PASS " if cond else "  FAIL ") + msg + (f"  [{detail}]" if detail != "" and not cond else ""))


class FakeFrame:
    sample_rate, samples_per_channel = 16000, 1600
    data = memoryview(b"\x00\x00" * 1600)


class FakeStream:
    def __init__(self, durations):
        self.durations = durations

    def push_frame(self, frame):
        pass

    def end_input(self):
        pass

    async def aclose(self):
        pass

    async def __aiter__(self):
        for d in self.durations:
            yield SimpleNamespace(type=agent.VADEventType.START_OF_SPEECH, timestamp=0.0, frames=[FakeFrame()],
                                  speech_duration=0.0)
            yield SimpleNamespace(type=agent.VADEventType.END_OF_SPEECH, timestamp=d, speech_duration=d,
                                  silence_duration=0.5)


async def no_frames():
    return
    yield


async def heard(durations, turns):
    """Which sounds reach on_utterance, and whether each was marked short."""
    got = []

    def on_utterance(uid, pcm, rate, ended, continues):
        slot = turns.reserve(ended, continues)
        got.append((uid, slot.short))
        slot.done.set_result(None)

    stats = agent.SessionStats()
    vad = SimpleNamespace(stream=lambda: FakeStream(durations))
    saver = SimpleNamespace(save=lambda *a: None)
    await agent.run_vad(no_frames(), vad, stats, saver, on_utterance, gate=turns)
    return got, stats


def make_turns(bodies, sent, payloads):
    async def call(payload):
        payloads.append(payload)
        return bodies.pop(0)

    async def publish(topic, message):
        sent.append(json.loads(message))

    return agent.BrainTurns(call, publish, agent.SessionStats(), "usr", None, "room")


async def say(turns, text, short=False, audio_ms=900):
    if short:
        turns.mark_short()
    slot = turns.reserve(0.0, False)
    await turns.handle(slot, "utt-001", text, "hi-IN", audio_ms, 0.0)


REPLY = {"ok": True, "brain_ms": 1, "pre_ms": 1, "tts_language": "hi-IN",
         "reply": {"reply_text": "Apply karun?", "ui_actions": [], "action": "smart_ask"}}


async def main():
    sent, payloads = [], []
    turns = make_turns([{**REPLY, "expects_yes_no": True, "session_language": "hi-IN"}, {"ok": True, "ignored": True},
                        dict(REPLY)], sent, payloads)
    got, stats = await heard([0.3, 0.42, 0.6], turns)
    check(got == [("utt-001", False)] and stats.dropped == 2, "nothing pending: 0.3 s and 0.42 s are dropped", got)

    await say(turns, "train late hai")
    check(turns.expects_yes_no and turns.min_utterance() == agent.MIN_ANSWER_S, "the brain's reply opens the question")
    got, stats = await heard([0.1, 0.2, 0.3, 0.42], turns)
    check([s for _u, s in got] == [True, True] and stats.dropped == 2,
          "pending: 0.3 s and 0.42 s are sent as short answers; under 0.25 s still dropped", got)

    await say(turns, "chai", short=True)
    check(payloads[-1].get("short_answer") is True and sent[-1]["type"] == "turn_skipped" and turns.expects_yes_no,
          "an ignored short sound: the page stops waiting and the question stays", sent[-1])

    await say(turns, "haan", short=True)
    check(turns.min_utterance() == agent.MIN_UTTERANCE_S, "a reply without a question: back to the normal minimum")
    check("short_answer" not in payloads[0], "a normal utterance is sent as before", payloads[0])


asyncio.run(main())
print("\nALL PASS" if not fails else f"\n{fails} FAILED")
sys.exit(1 if fails else 0)
