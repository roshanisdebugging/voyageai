"""The language framework, agent side. Offline: no network, no LiveKit server, no Sarvam, no backend.

 - spoken_language(): hi / en / bn exactly as before (the chosen language, else the STT language, else the last); a chosen
   language added by a pack is its own code; an unknown choice is ignored.
 - _stt_pin(): None for hi / en / bn / auto and with no context (the STT call is then the one from before); the pin
   for a pack language.
 - transcribe_and_send(): no pin -> transcribe_both(pcm) exactly as before; a pin -> transcribe_both(pcm, pin=...).

Run from backend/livekit_voice with the agent venv:  .venv/Scripts/python test_lang_framework.py
"""
import asyncio
import os
import sys

os.environ["VOICE_BETA_LANGUAGES"] = "zz"      # beta languages are off until the server's env lists them
from types import SimpleNamespace

sys.path.insert(0, ".")
sys.path.insert(0, os.path.join("..", ".."))   # unused; the agent adds backend/ itself
import agent  # noqa: E402
from voice import languages as L  # noqa: E402  (agent's imports put backend/ on the path)

fails = 0


def check(cond, msg, detail=""):
    global fails
    fails += 0 if cond else 1
    print(("  PASS " if cond else "  FAIL ") + msg + (f"  [{detail}]" if detail and not cond else ""))


L.LANGUAGES["zz"] = L.Language("zz", "Zed", "Zed", stt_code="zz", tts_code="zz-IN", prompt_name="Zed", has_templates=False,
                               pack=True, beta=True, sarvam_stt_code="zz-IN", speaker="zeta_zz_conversational")

print("spoken_language")
sl = agent.spoken_language
check(all(sl(c, None) == c for c in ("hi", "en", "bn")), "hi / en / bn chosen: that language")
check(sl("auto", "bn-IN") == "bn" and sl("auto", "en-IN") == "en" and sl("auto", "hi-IN") == "hi" and sl("auto", "ta-IN") == "hi",
      "auto: from the STT language, as before (any other code -> hi)")
check(sl(None, None, "en") == "en" and sl(None, None, "weird") == "hi", "nothing: the last one, else hi")
check(sl("zz", "hi-IN") == "zz", "a chosen pack language is its own code")
check(sl("qq", "en-IN") == "en" and sl("ta", None) == "hi", "an unknown choice is ignored")

print("_stt_pin")
ctx = lambda v: SimpleNamespace(context={"voice_language": v})  # noqa: E731
check(all(agent._stt_pin(ctx(v)) is None for v in ("hi", "en", "bn", "auto", None, "qq")), "no pin for hi / en / bn / auto / unknown")
check(agent._stt_pin(None) is None and agent._stt_pin(SimpleNamespace(context=None)) is None, "no slot / no context: no pin")
check(agent._stt_pin(ctx("zz")) == "zz-IN", "a pack language: its Sarvam code")

print("the real pack languages, in the agent's own venv (no database packages: a pack must not be installed here)")
real = {code: lang for code, lang in dict.items(L.LANGUAGES) if lang.pack and code != "zz"}
os.environ["VOICE_BETA_LANGUAGES"] = "zz," + ",".join(real)
for code, lang in real.items():
    check(agent._stt_pin(ctx(code)) == lang.sarvam_stt_code and L.speaker(code) == lang.speaker,
          f"{code}: pinned to {lang.sarvam_stt_code}, voice {lang.speaker}", (agent._stt_pin(ctx(code)), L.speaker(code) if True else None))
import acks  # noqa: E402
check(all(code in acks.texts() and code in acks.line_texts()["stt_failed"] for code in real), "every pack has its ack and failure lines")
os.environ["VOICE_BETA_LANGUAGES"] = "zz"

print("transcribe_and_send")
seen = []


async def fake_both(pcm, providers=None, pin="<none>"):
    seen.append(pin)
    return {"sarvam": {"text": "x", "language": "hi-IN", "seconds": 0.1, "error": None, "echo": False}}


async def run(slot):
    stats = agent.SessionStats() if hasattr(agent, "SessionStats") else None

    async def publish(topic, message):
        return None
    saver = SimpleNamespace(save_text=lambda uid, results: None)
    await agent.transcribe_and_send("u1", b"\x00\x00" * 160, 0.0, stats, saver, publish, slot=slot, turns=None)


agent.transcribe_both = fake_both
asyncio.run(run(None))
asyncio.run(run(SimpleNamespace(context={"voice_language": "bn"})))
asyncio.run(run(SimpleNamespace(context={"voice_language": "zz"})))
check(seen == ["<none>", "<none>", "zz-IN"], "no pin: the old call (no pin argument at all); a pack language: pin=zz-IN", seen)

print(f"\n{fails} check(s) failed" if fails else "\nAll checks passed")
sys.exit(1 if fails else 0)
