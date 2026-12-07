"""
The LiveKit side of the language framework (a language added by a pack): Sarvam STT pin, the language's own speaker,
its ack / failure lines, and the beta gate. A made-up language "zz" stands in for a real one. No real STT, TTS, AI or
network call; nothing is generated (no make_acks).

Also proves that hi / en / bn / Auto are unchanged:
  - tts_service.resolve_speaker gives the SAME answer as the version before the framework when no language speaker is
    passed (compared with the old source from git, over every speaker x model x env case);
  - the Sarvam STT request without a pin has exactly the old form fields;
  - ack / line file names (hashes) for hi / en / bn are the old ones.

Run from backend/: python -m tests.test_voice_lang_livekit
"""
import ast
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import types
from pathlib import Path
from unittest import mock

import tests.voice_route_harness as H  # first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND / "livekit_voice"))
os.environ["VOICE_BETA_LANGUAGES"] = "zz"      # beta languages are off until the server's env lists them
for name in ("VOICE_TTS_SPEAKER", "SARVAM_TTS_MODEL", "SARVAM_TTS_PACE", "SARVAM_TTS_SAMPLE_RATE", "VOICE_TTS_ENABLED",
             "ACK_TEXT_ZZ", "LINE_STT_FAILED_ZZ"):
    os.environ.pop(name, None)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


import tts_service
from voice import agent, languages as L, lang_packs as LP, pending as P
from voice.languages import Language

# ---- a made-up pack language --------------------------------------------------------------------------------------
L.LANGUAGES["zz"] = Language("zz", "Zed (beta)", "Zed", stt_code="zz", tts_code="zz-IN", prompt_name="Zed",
                             has_templates=False, pack=True, beta=True, livekit_only=True, sarvam_stt_code="zz-IN",
                             speaker="zeta_zz_conversational", script=(0x0F00, 0x0FFF))
pack = types.ModuleType("voice.lang_packs.zz")
pack.CODE = "zz"
pack.TABLES, pack.WORDS, pack.STRINGS, pack.DATA, pack.FUNCS = {}, {}, {}, {}, {}
pack.ACK = "zz one moment"
pack.LINES = {"stt_failed": "zz stt failed", "backend_failed": "zz backend failed", "stt_limit": "zz limit"}
sys.modules["voice.lang_packs.zz"] = pack

print("== 1. tts_service.resolve_speaker: unchanged without a language speaker")
old_src = subprocess.run(["git", "show", "caa4f06:backend/tts_service.py"], cwd=BACKEND, capture_output=True, text=True,
                         encoding="utf-8").stdout
fn_node = next(n for n in ast.parse(old_src).body if isinstance(n, ast.FunctionDef) and n.name == "resolve_speaker")
ns = dict(vars(tts_service))
exec(compile(ast.Module([fn_node], []), "old_tts_service", "exec"), ns)
old_resolve = ns["resolve_speaker"]
cases = 0
same = True
for env_speaker in (None, "", "aayan_hi_conversational", "ritu"):
    for model in (None, "bulbul:v3", "bulbul:v4-flash", "bulbul:v2"):
        for speaker in (None, "", "ritu", "rahul", "meera", "arvind", "male", "female", "aayan_hi_conversational", "x_y", "weird"):
            with mock.patch.dict(os.environ, {"SARVAM_TTS_MODEL": "bulbul:v4-flash"}):
                if env_speaker is None:
                    os.environ.pop("VOICE_TTS_SPEAKER", None)
                else:
                    os.environ["VOICE_TTS_SPEAKER"] = env_speaker
                cases += 1
                a, b = old_resolve(speaker, model), tts_service.resolve_speaker(speaker, model)
                c3 = tts_service.resolve_speaker(speaker, model, None)
                if not (a == b == c3):
                    same = False
                    print("   differs:", env_speaker, model, speaker, a, b, c3)
check(f"the same answer as before for all {cases} (env speaker x model x speaker) cases", same and cases == 176, cases)
with mock.patch.dict(os.environ, {"VOICE_TTS_SPEAKER": "aayan_hi_conversational"}):
    check("with a language speaker (v4 model) that voice is used, even when VOICE_TTS_SPEAKER is set",
          tts_service.resolve_speaker("aayan_hi_conversational", "bulbul:v4-flash", "zeta_zz_conversational")
          == "zeta_zz_conversational")
    check("a language speaker is ignored on bulbul:v3 (its names are v3's)",
          tts_service.resolve_speaker("ritu", "bulbul:v3", "zeta_zz_conversational") == "ritu")
    check("... and None means the global voice, as before",
          tts_service.resolve_speaker("ritu", "bulbul:v4-flash", None) == "aayan_hi_conversational")

print("\n== 2. the language table: speaker per language, hi / en / bn keep the global voice")
check("hi-IN / en-IN / bn-IN have no own speaker", all(L.speaker_for_tts_code(c) is None for c in ("hi-IN", "en-IN", "bn-IN")))
check("the made-up language has its own", L.speaker_for_tts_code("zz-IN") == "zeta_zz_conversational")
check("hi / en / bn / auto / unknown: no STT pin, not beta, not livekit-only",
      all(L.sarvam_stt_code(c) is None and not L.is_beta(c) for c in ("hi", "en", "bn", "auto", "xx", None)))
check("the made-up language: pin zz-IN, beta, speaker, script", L.sarvam_stt_code("zz") == "zz-IN" and L.is_beta("zz")
      and L.speaker("zz") == "zeta_zz_conversational" and L.script_range("zz") == (0x0F00, 0x0FFF))
check("script_range: none for hi / en / bn", all(L.script_range(c) is None for c in ("hi", "en", "bn", None)))

print("\n== 3. the speaker reaches Sarvam (LiveKit TTS, REST and stream)")
import tts_live
sent = []


class FakeResp:
    status_code = 200

    def json(self):
        return {"audios": []}


def fake_post(url, json=None, **kw):
    sent.append(json)
    return FakeResp()


with mock.patch.dict(os.environ, {"VOICE_TTS_SPEAKER": "aayan_hi_conversational", "SARVAM_API_KEY": "k",
                                  "SARVAM_TTS_MODEL": "bulbul:v4-flash"}):
    with mock.patch.object(tts_service, "SARVAM_API_KEY", "k"), mock.patch.object(tts_live, "_session") as sess:
        sess.return_value.post = fake_post
        for code in ("hi-IN", "bn-IN", "zz-IN"):
            tts_live.synthesize("hello", code)
        speakers = {s["language_code"]: s.get("speaker") for s in sent}
        check("REST: hi-IN and bn-IN are spoken with the global voice, zz-IN with its own",
              speakers == {"hi-IN": "aayan_hi_conversational", "bn-IN": "aayan_hi_conversational",
                           "zz-IN": "zeta_zz_conversational"}, speakers)

    posted = []

    class FakeStreamResp:
        status = 200

        class content:
            @staticmethod
            async def iter_any():
                yield b"\x01\x00" * 100

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

    class FakeHttp:
        def post(self, url, json=None, headers=None):
            posted.append(json)
            return FakeStreamResp()

    async def stream(code):
        s = tts_live.SpeechStream("hello", code, FakeHttp())
        await s.run()
        return s.error

    errs = [asyncio.run(stream(c)) for c in ("hi-IN", "zz-IN")]
    check("stream: the same, per language", [p["speaker"] for p in posted] == ["aayan_hi_conversational", "zeta_zz_conversational"]
          and errs == [None, None], ([p["speaker"] for p in posted], errs))

print("\n== 4. ack and failure lines")
import acks
rate = 24000
old_key = lambda code, text: hashlib.sha1("|".join([text, code, tts_live.tts_speaker(), tts_service.tts_model(),  # noqa: E731
                                                    str(tts_service.tts_pace()), str(rate)]).encode("utf-8")).hexdigest()[:12]
check("hi / en / bn ack and line file names are the old ones (same hash)",
      all(acks._voice_key(code, text, rate) == old_key(code, text)
          for _l, (code, text) in {k: v for k, v in acks.texts().items() if k in ("hi", "en", "bn")}.items()))
check("... for the failure lines too", all(acks._voice_key(code, text, rate) == old_key(code, text)
                                           for name, langs in acks.line_texts().items()
                                           for l, (code, text) in langs.items() if l in ("hi", "en", "bn")))
t = acks.texts()
check("a pack language's ack is added, in its own code", t.get("zz") == ("zz-IN", "zz one moment"), t.get("zz"))
check("... and its three failure lines", all(acks.line_texts()[n].get("zz", (None,))[0] == "zz-IN"
                                            for n in ("stt_failed", "backend_failed", "stt_limit")))
check("its file name is made with its own voice (not the global one)",
      acks._voice_key("zz-IN", "zz one moment", rate)
      == hashlib.sha1("|".join(["zz one moment", "zz-IN", "zeta_zz_conversational", tts_service.tts_model(),
                                str(tts_service.tts_pace()), str(rate)]).encode("utf-8")).hexdigest()[:12])
check("hi / en / bn ack texts are unchanged", {k: v for k, v in t.items() if k != "zz"} == acks.DEFAULT_TEXTS)
check("make_acks --list needs no Sarvam call and lists the new language",
      any(row[0] == "ack-zz" for row in acks.listing(rate)))

print("\n== 5. Sarvam STT: no pin = the request as before; a pin = that language, native script")
import stt_compare as S
posts = []


class SttResp:
    status_code = 200

    def __init__(self, lang):
        self.lang = lang

    def json(self):
        return {"transcript": "namaste", "language_code": self.lang}


def fake_stt_post(url, headers=None, files=None, data=None, timeout=None):
    posts.append(data)
    return SttResp(heard[0])


heard = ["hi-IN"]
with mock.patch.dict(os.environ, {"SARVAM_API_KEY": "k"}), mock.patch.object(S, "_session") as ss:
    ss.return_value.post = fake_stt_post
    S.sarvam_stt(b"\x00\x00" * 160)
    check("no pin: exactly the old form fields",
          posts[-1] == {"model": "saaras:v4", "mode": "translit", "language_code": "unknown", "keyterms": '["trips"]'}, posts[-1])
    heard[0] = "zz-IN"
    r = S.sarvam_stt(b"\x00\x00" * 160, pin="zz-IN")
    check("pin zz-IN: language_code zz-IN, mode codemix, same model and keyterms",
          posts[-1] == {"model": "saaras:v4", "mode": "codemix", "language_code": "zz-IN", "keyterms": '["trips"]'}, posts[-1])
    check("... the result is the plain answer", r["text"] == "namaste" and r["language"] == "zz-IN")
    heard[0] = "hi-IN"
    import logging
    records = []

    class Catch(logging.Handler):
        def emit(self, rec):
            records.append(rec.getMessage())

    h = Catch()
    logging.getLogger("cruiser-agent").addHandler(h)
    try:
        r = S.sarvam_stt(b"\x00\x00" * 160, pin="zz-IN")
    finally:
        logging.getLogger("cruiser-agent").removeHandler(h)
    check("pinned, but Sarvam heard hi-IN: the turn goes on with that answer (no crash)", r["text"] == "namaste"
          and r["language"] == "hi-IN")
    check("... and one log line with the two CODES only (no words)", len(records) == 1 and "zz-IN" in records[0]
          and "hi-IN" in records[0] and "namaste" not in records[0], records)

calls = []


def prov_sarvam(pcm, pin=None):
    calls.append(("sarvam", pin))
    return {"text": "x", "language": "hi-IN", "stt_seconds": 0.1}


def prov_openai(pcm):
    calls.append(("openai",))
    return {"text": "y", "language": "en", "stt_seconds": 0.1}


asyncio.run(S.transcribe_both(b"", {"sarvam": prov_sarvam, "openai": prov_openai}))
asyncio.run(S.transcribe_both(b"", {"sarvam": prov_sarvam, "openai": prov_openai}, pin="zz-IN"))
check("transcribe_both: no pin calls providers with the audio only; a pin goes to Sarvam only",
      calls == [("sarvam", None), ("openai",), ("sarvam", "zz-IN"), ("openai",)], calls)

print("\n== 6. the beta gate (brain route): an unrecognised yes / no is asked again")
H.seed_trips()
R = H.fake_redis
_n = [0]


def conv():
    _n[0] += 1
    return f"voice-beta-{_n[0]}"


def llm():
    H.LLM["fn"] = lambda messages: {"content": "ok.", "tool_calls": []}
    H.LLM["calls"], H.LLM["last"] = 0, None


def turn(c, text, cid, voice_language="zz", language="zz-IN"):
    return H.post_turn(c, H.turn_body(conversation_id=cid, text=text, language=language, voice_language=voice_language,
                                      trip_id=...)).json()


def map_pending(cid):
    agent.save_pending(R, H.OWNER, cid, [{"type": "map_focus", "lat": 26.9, "lng": 75.8, "name": "Hawa Mahal"},
                                         {"type": "navigate", "to": "/map"}])


with H.TestClient(H.app) as c:
    for said in ("blah blah", "maybe later perhaps", "zzzz"):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, said, cid)
        check(f"beta, 'show on the map?' open: {said!r} is asked again, nothing runs, the model is not called",
              b["reply"]["action"] == "unclear" and not b["reply"].get("ui_actions") and H.LLM["calls"] == 0
              and R.get(agent._pending_key(H.OWNER, cid)) is not None, (b["reply"], H.LLM["calls"]))
    cid = conv()
    map_pending(cid)
    llm()
    b = turn(c, "yes", cid)
    check("beta: a recognised yes still runs the question", any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []),
          b["reply"])
    cid = conv()
    llm()
    b = turn(c, "what is the weather", cid)
    check("beta, nothing open: a normal sentence is not re-asked (it goes to the model)", H.LLM["calls"] == 1
          and b["reply"]["action"] != "unclear", (b["reply"]["action"], H.LLM["calls"]))
    for vl, lang in (("hi", "hi-IN"), ("en", "en-IN"), ("bn", "bn-IN"), ("auto", "hi-IN")):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, "blah blah", cid, voice_language=vl, language=lang)
        check(f"{vl}: the gate is not used (this unclear answer reaches the model as before)",
              H.LLM["calls"] == 1 or b["reply"]["action"] == "unclear" and vl == "bn", (vl, b["reply"]["action"], H.LLM["calls"]))

print(f"\n{results.count(False)} check(s) failed" if False in results else f"\nAll {len(results)} checks passed")
sys.exit(1 if False in results else 0)
