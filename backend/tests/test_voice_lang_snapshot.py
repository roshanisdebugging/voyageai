"""
Snapshot of everything the voice code says or reads per language TODAY (hi / en / bn / auto). The language framework
(voice_language_framework) must keep all of it byte for byte: this test is written first and must pass unchanged
after the refactor.

What is captured (tests/fixtures/voice_lang_snapshot.json):
  1. every module-level dict keyed by "hi" / "en" / "bn" in the voice, booking, tool and guide modules: the fixed
     replies, screen labels, "or"/"and" words, ack and failure line texts, STT hints, the model's voice rules ...
  2. a fingerprint (length + hash) of every module-level word list / set of strings: yes / no / cancel / edit /
     delete words, numbers, months, day words ... (so a changed or reordered list is noticed);
  3. behaviour: yes / no / cancel / delete / acknowledgement / edit decisions and number, budget and purpose parsing
     over a corpus; the language table API (choice -> templates, STT pin, TTS code, model line); TTS code maps and
     speaker resolution; the system prompt per choice; the STT requests (OpenAI and Sarvam: exact form fields); the
     number / date / distance words; the read-back; the agent's pre-made line language rule;
  4. end to end through /internal/voice/turn and /internal/voice/control with the real brain and a fake model:
     reply text, action and spoken language, for each language choice.

Run from backend/:  python -m tests.test_voice_lang_snapshot            (compare)
                    python -m tests.test_voice_lang_snapshot --write    (regenerate the fixture; only on purpose)
"""
import ast
import hashlib
import importlib
import io
import json
import logging
import os
import sys
import uuid
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import tests.voice_route_harness as H  # first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
os.environ["VOICE_BETA_LANGUAGES"] = ""      # this test expects the beta languages off (they are on by default)
sys.path.insert(0, str(BACKEND / "livekit_voice"))      # the agent imports its modules from its own folder
FIXTURE = Path(os.environ.get("SNAPSHOT_FIXTURE") or BACKEND / "tests" / "fixtures" / "voice_lang_snapshot.json")
for name in ("ACK_TEXT_HI", "ACK_TEXT_EN", "ACK_TEXT_BN", "VOICE_STT_LANGUAGES", "VOICE_STT_PROMPT", "VOICE_TTS_SPEAKER",
             "SARVAM_TTS_MODEL", "SARVAM_TTS_PACE", "SARVAM_TTS_SAMPLE_RATE", "VOICE_TTS_ENABLED") + tuple(
        f"LINE_{n}_{l}" for n in ("STT_FAILED", "BACKEND_FAILED", "STT_LIMIT") for l in ("HI", "EN", "BN")):
    os.environ.pop(name, None)

LANGS = {"hi", "en", "bn"}
MODULES = ["voice.agent", "voice.draft", "voice.booking_voice", "voice.pages", "voice.pipeline", "voice.tools.lookups",
           "voice.tools.actions", "voice.tools.smart", "voice.languages", "voice.lang", "voice.tts", "voice.stt",
           "voice.confirm_words", "voice.bn_words", "voice.text_utils", "voice.messages", "booking_flow", "booking_mail",
           "tour_guide_service", "guide_places", "trip_purpose", "tts_service", "livekit_voice.acks",
           "livekit_voice.brain_route", "livekit_voice.stt_compare", "livekit_voice.roman_bn"]
SKIP_NAMES = {"_NUM", "_MON", "_FALLBACK_LOGGED", "_FALLBACK_LOCK", "_FALLBACK_MAX"}   # caches / runtime state


def norm(o):
    if isinstance(o, dict):
        return {str(k): norm(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [norm(v) for v in o]
    if isinstance(o, (set, frozenset)):
        return sorted(norm(v) for v in o)
    if o is None or isinstance(o, (str, int, float, bool)):
        return o
    return f"<{type(o).__name__}>"


def sha(o) -> str:
    return hashlib.sha1(json.dumps(norm(o), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def collect_dicts(snap):
    def walk(o, path):
        if isinstance(o, dict):
            if o and all(isinstance(k, str) for k in o) and set(o) <= LANGS:
                snap[path] = norm(o)
                return
            for k, v in o.items():
                walk(v, f"{path}/{k}")
    for m in MODULES:
        mod = importlib.import_module(m)
        for n, v in sorted(vars(mod).items()):
            if not n.startswith("__") and n not in SKIP_NAMES:
                walk(v, f"{m}:{n}")


def collect_collections(snap):
    for m in MODULES:
        mod = importlib.import_module(m)
        for n, v in sorted(vars(mod).items()):
            if n.startswith("__") or n in SKIP_NAMES or not n.strip("_").replace("_", "").isupper():
                continue
            if isinstance(v, (set, frozenset, list, tuple)) and v and all(isinstance(x, str) for x in v):
                snap[f"{m}:{n}"] = {"len": len(v), "sha": sha(sorted(v) if isinstance(v, (set, frozenset)) else list(v))}
            elif isinstance(v, dict) and v and all(isinstance(k, str) and isinstance(x, (str, int)) for k, x in v.items()) \
                    and not set(v) <= LANGS:
                snap[f"{m}:{n}"] = {"len": len(v), "sha": sha(v)}


CORPUS = ["haan", "han ji", "ha", "yes", "yeah", "ok", "okay chalo", "theek hai", "sahi hai", "bilkul", "nahi", "nahin",
          "no", "na", "mat karo", "cancel", "cancel karo", "rehne do", "haan bana do", "bana do", "kar do", "go ahead",
          "dhanyavaad", "thank you", "shukriya", "dikhao", "kholo", "dobara banao", "meri trip delete karo", "delete my trip",
          "isi trip mein hotel add karo", "kal ka plan badlo", "pata nahi", "abhi nahi", "skip", "hello", "Goa kahan hai",
          "हाँ", "हां जी", "ठीक है", "बिल्कुल", "नहीं", "ना", "मत करो", "कैंसल करो", "रद्द करो", "बना दो", "धन्यवाद",
          "मेरी ट्रिप डिलीट करो", "इसी ट्रिप में होटल जोड़ो", "पता नहीं", "छोड़ो",
          "হ্যাঁ", "হ্যাঁ, ঠিক আছে", "ঠিক আছে", "অবশ্যই", "না", "না, দরকার নেই", "বাতিল", "থাক", "হ্যাঁ বানিয়ে দিন",
          "আমার ট্রিপ মুছে দিন", "ধন্যবাদ", "জানি না", "এখন না", "বাদ দিন", "ঠিক নেই", "ক্যানসেল করুন",
          "hyan dekhao", "hyan baniye din", "thik ache", "batil koro", "?? !!", "a", "50000", "500 hai", ""]
NUM_CORPUS = ["25", "পঁচিশ", "এক", "दो", "teen", "chaar", "five", "twelve", "১২", "पांच", "কেউ নেই", "do teen", "nahi", "x"]
BUDGET_CORPUS = ["50 hazaar", "50000", "1.5 lakh", "पचास हजार", "৫০ হাজার", "পঞ্চাশ হাজার", "1.5 লাখ", "dedh lakh", "abc"]
PURPOSE_CORPUS = ["hackathon ke liye", "kaam se", "office meeting", "ghoomne", "तीर्थ यात्रा", "অফিসের মিটিং", "তীর্থে যাব",
                  "জানি না", "pata nahi", "family trip"]
DETECT_CORPUS = ["Mujhe Delhi jaana hai", "show my trips", "आप कैसे हैं", "আমি যেতে চাই", "trip dikhao", "hello there", "", "123"]
CHOICES = ["auto", "hi", "en", "bn", "xx", "", None, "HI", " bn ", "ta"]


def stt_pin(choice):
    """The STT code of a chosen language as a list, or None for auto."""
    from voice import languages as L
    lang = L.chosen(choice)
    return [lang.stt_code] if lang is not None else None


def behaviour(snap):
    from voice import agent, booking_voice as BV, draft as D, languages as L, lang as VL, tts as VT, stt as VS
    from voice import confirm_words as CW, pipeline
    from voice.tools import lookups
    from trip_purpose import classify_purpose
    import tts_service
    trip = SimpleNamespace(id="trip_x", title="Jaipur trip", start_date="2027-02-01", end_date="2027-02-03")
    snap["decisions"] = {t: {
        "yes_or_no": agent.yes_or_no(t), "plan_offer_yes": agent.plan_offer_yes(t), "positive": CW.is_positive_confirmation(t),
        "booking_yes_no": BV.yes_no(t), "booking_cancel": BV.is_cancel(t), "booking_decide": BV.is_decide(BV.tokens(t)),
        "starts_cancel": agent._starts_cancel(t), "delete": agent.is_delete_request(t), "ack": agent.is_acknowledgement(t),
        "edit": agent.is_trip_edit_request(t, trip), "garbled": agent.is_garbled(t),
        "origin_skip": agent.origin_skip_kind(t, True), "origin_skip_unasked": agent.origin_skip_kind(t, False),
        "detect": VL.detect_lang(t, "hi"), "sarvam_code": VT.sarvam_language(VL.detect_lang(t, "en")),
    } for t in CORPUS}
    snap["parse"] = {
        "int": {t: D.parse_int(t) for t in NUM_CORPUS}, "budget": {t: D.parse_budget(t) for t in BUDGET_CORPUS},
        "purpose": {t: norm(classify_purpose(t)) for t in PURPOSE_CORPUS},
        "detect_fallback": {f"{t}|{f}": VL.detect_lang(t, f) for t in DETECT_CORPUS for f in (None, "en", "hi", "bn")},
    }
    snap["languages_api"] = {str(c): {
        "normalize": L.normalize_choice(c), "chosen": getattr(L.chosen(c), "code", None),
        "template_lang": L.template_lang(c, "snap-conv"), "stt": stt_pin(c), "tts": L.tts_code(c),
        "rule": L.reply_rule(c)} for c in CHOICES}
    snap["languages_api"]["_tkey"] = {str(c): L.tkey(c) for c in ("hi", "en", "bn", "ta", None, "")}
    snap["languages_api"]["_screen_lang"] = {str(c): L.screen_lang(c) for c in ("hi", "en", "bn", "ta", None, "")}
    snap["languages_api"]["_table"] = {k: [v.name, v.native_name, v.stt_code, v.tts_code, v.prompt_name, v.has_templates,
                                           v.selectable] for k, v in L.LANGUAGES.items()}
    snap["tts"] = {
        "sarvam_language": {str(c): VT.sarvam_language(c) for c in ("hi", "ur", "en", "bn", "ta", "xx", None, "", "HI")},
        "template_language": {f"{s}|{t}": agent.template_language(s, t) for s in (None, "en", "hi", "bn")
                              for t in (None, "Mujhe Delhi jaana hai", "show my trips", "আমি যেতে চাই")},
    }
    speakers = {}
    for model in ("bulbul:v3", "bulbul:v4-flash"):
        for env in (None, "ritu", "aayan_hi_conversational"):
            for given in (None, "ritu", "meera", "arvind", "xx", "aayan_hi_conversational", "female"):
                with mock.patch.dict(os.environ, {"VOICE_TTS_SPEAKER": env} if env else {}, clear=False):
                    if not env:
                        os.environ.pop("VOICE_TTS_SPEAKER", None)
                    speakers[f"{model}|{env}|{given}"] = tts_service.resolve_speaker(given, model)
    snap["tts"]["resolve_speaker"] = speakers
    snap["tts"]["retry_language"] = {f"{m}|{s}|{l}": tts_service._retry_language(m, s, l) for m in ("bulbul:v3", "bulbul:v4-flash")
                                     for s in (None, "ritu", "aayan_hi_conversational", "x_bn_y") for l in ("en-IN", "hi-IN", "bn-IN")}
    snap["tts"]["speaker_default"] = VT.tts_speaker()
    snap["tts"]["model"], snap["tts"]["pace"], snap["tts"]["rate"] = tts_service.tts_model(), tts_service.tts_pace(), tts_service.tts_sample_rate()
    prompts = {}
    for c in CHOICES:
        text = agent.build_system_prompt("/home", None, today="Friday 01 January 2027 (2027-01-01)",
                                         reply_rule=L.reply_rule(c))
        prompts[str(c)] = {"len": len(text), "sha": sha(text)}
    snap["prompt"] = prompts
    snap["prompt_default"] = {"len": len(agent.build_system_prompt("/home", trip, today="x")),
                              "sha": sha(agent.build_system_prompt("/home", trip, today="x"))}
    snap["words"] = {
        "nights": {f"{n}|{l}": D.nights_words(n, l) for n in list(range(0, 13)) + [30] for l in ("hi", "en", "bn")},
        "say_date": {f"{d}|{l}": D.say_date(date.fromisoformat(d), l) for d in ("2027-01-05", "2027-12-31", "2027-06-15")
                     for l in ("hi", "en", "bn", None)},
        "rough_distance": {f"{m}|{l}": lookups.rough_distance(m, l) for m in (30, 120, 999, 1000, 1234, 15500, 250000)
                           for l in ("hi", "en", "bn")},
        "day_words": {f"{d}|{l}": lookups._day_words(date.fromisoformat(d), date(2027, 1, 5), l)
                      for d in ("2027-01-05", "2027-01-06", "2027-01-07", "2027-01-20") for l in ("hi", "en", "bn")},
        "or_and": {"or": dict(L.OR_WORD), "and": dict(L.AND_WORD)},
    }
    draft = D.TripDraftState(destination={"name": "Darjeeling"}, origin_city={"name": "Kolkata"}, start_date="2027-03-10",
                             end_date="2027-03-12", adults=2, children=1, budget_inr=40000, purpose_type="event",
                             purpose_text="hackathon", base_area={"name": "Mall Road"})
    plain = D.TripDraftState(destination={"name": "Goa"}, start_date="2027-03-10", end_date="2027-03-12", adults=1,
                             children=0, budget_inr=15000)
    snap["readback"] = {f"{n}|{l}": D.readback(d, l) for n, d in (("full", draft), ("plain", plain)) for l in ("hi", "en", "bn")}
    snap["summary"] = {}
    for n, d in (("full", draft), ("plain", plain)):
        for l in ("hi", "en", "bn"):
            try:
                snap["summary"][f"{n}|{l}"] = D.SUMMARY[l].format(dest="Goa", origin="", start="x", end="y", who="z", budget=1)
            except Exception as err:
                snap["summary"][f"{n}|{l}"] = type(err).__name__


def stt_requests(snap):
    """The exact STT requests: OpenAI (push-to-talk) and Sarvam (LiveKit agent). The framework changes neither for hi/en/bn/auto."""
    from voice import stt as VS
    import stt_compare
    sent = []

    def fake_post(url, headers=None, files=None, data=None, timeout=None):
        sent.append(norm(data))
        return SimpleNamespace(status_code=200, json=lambda: {"text": "x", "language": "hindi"})
    pcm = b"\x00\x00" * 1600
    with mock.patch.object(VS.requests, "post", fake_post):
        os.environ["OPENAI_API_KEY"] = "test-key-not-real"
        for langs in (None, ["bn"], ["hi"], ["en"]):
            VS.OpenAITranscribeSTT().transcribe(pcm, languages=langs)
    snap["stt_openai_form"] = sent[:]
    sent.clear()
    os.environ["SARVAM_API_KEY"] = "test-key-not-real"

    class FakeSession:
        def post(self, url, headers=None, files=None, data=None, timeout=None):
            sent.append({"url": url, "data": norm(data), "header_names": sorted(headers or {}), "timeout": timeout})
            return SimpleNamespace(status_code=200, json=lambda: {"transcript": "x", "language_code": "bn-IN"})
    with mock.patch.object(stt_compare, "_session", lambda: FakeSession()):
        stt_compare.sarvam_stt(pcm)
    snap["stt_sarvam_form"] = sent[:]
    snap["stt_sarvam_consts"] = [stt_compare.SARVAM_MODEL, stt_compare.SARVAM_MODE, stt_compare.SARVAM_LANGUAGE,
                                 stt_compare.SARVAM_KEYTERMS]


def agent_rules(snap):
    """livekit_voice/agent.py needs the agent's own venv, so its pure language function is read from the source."""
    src = (BACKEND / "livekit_voice" / "agent.py").read_text(encoding="utf-8")
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "spoken_language")
    ns = {"Optional": __import__("typing").Optional}
    exec(compile(ast.Module([fn], []), "agent.py", "exec"), ns)
    spoken = ns["spoken_language"]
    snap["agent_spoken_language"] = {f"{c}|{s}|{l}": spoken(c, s, l) for c in (None, "", "auto", "hi", "en", "bn", "ta", "BN")
                                     for s in (None, "", "hi-IN", "en-IN", "bn-IN", "ta-IN", "ur-IN", "EN")
                                     for l in ("hi", "en", "bn", "xx")}
    import acks
    snap["acks"] = {"texts": norm(acks.texts()), "lines": norm(acks.line_texts()), "cache_name_prefix": [
        acks.path_for("hi", "hi-IN", "x", 24000).name[:6], acks.line_path("stt_failed", "bn", "bn-IN", "x", 24000).name[:24]]}
    snap["brain_route_language"] = {c: __import__("livekit_voice.brain_route", fromlist=["x"])._brain_language(c)
                                    for c in ("hi-IN", "bn-IN", "en-IN", "ta-IN", None, "", "unknown")}


def end_to_end(snap):
    """Fixed replies through the real brain route, per language choice."""
    import openai_client
    from voice import agent, pipeline, languages as L
    H.seed_trips()
    cases = [("dhanyavaad", "hi-IN"), ("thank you", "en-IN"), ("ধন্যবাদ", "bn-IN"), ("meri trip delete karo", "hi-IN"),
             ("delete my trip", "en-IN"), ("আমার ট্রিপ মুছে দিন", "bn-IN"), ("?? !!", "hi-IN"), (".", "en-IN"),
             ("isi trip mein hotel add karo", "hi-IN"), ("hyan dekhao", "bn-IN"), ("Hyan dekhao.", "unknown"),
             ("map kholo", "hi-IN"), ("show my plan", "en-IN"), ("Goa mein kya dekhein?", "hi-IN"),
             ("what should I see in Goa?", "en-IN"), ("গোয়ায় কী দেখব?", "bn-IN"), ("kya", None)]
    out = {}
    logging.disable(logging.CRITICAL)        # the voice logger prints every turn
    with H.TestClient(H.app) as c:
        for choice in ("auto", "hi", "en", "bn"):
            for text, stt_lang in cases:
                for llm_kind in ("text", "navigate", "down", "crash"):
                    if llm_kind != "text" and text not in ("map kholo", "show my plan", "Goa mein kya dekhein?"):
                        continue

                    def fn(messages, kind=llm_kind):
                        if kind == "down":
                            raise openai_client.LLMError("x")
                        if kind == "crash":
                            raise RuntimeError("bug")
                        if kind == "navigate":
                            return {"content": None, "tool_calls": [{"name": "navigate", "arguments": {"page": "map"}}]}
                        return {"content": "Calangute Beach dekhiye.", "tool_calls": []}
                    H.LLM["fn"] = fn
                    cid = f"voice-snap-{uuid.uuid4().hex[:8]}"
                    with redirect_stdout(io.StringIO()):
                        r = H.post_turn(c, H.turn_body(conversation_id=cid, text=text, language=stt_lang,
                                                       voice_language=choice, trip_id=H.OWN_TRIP)).json()
                    rep = r.get("reply") or {}
                    out[f"{choice}|{text}|{stt_lang}|{llm_kind}"] = {
                        "ok": r.get("ok"), "error": r.get("error"), "reply": rep.get("reply_text"), "action": rep.get("action"),
                        "ui": [a.get("type") for a in rep.get("ui_actions") or []], "tts": r.get("tts_language")}
            for kind in ("confirm", "cancel", "draft_done"):
                cid = f"voice-snap-{uuid.uuid4().hex[:8]}"
                res = c.post("/internal/voice/control", headers={"x-agent-secret": H.SECRET},
                             json={"user_id": H.OWNER, "conversation_id": cid, "kind": kind, "voice_language": choice}).json()
                out[f"control|{choice}|{kind}"] = norm({k: v for k, v in (res.get("result") or {}).items() if k != "pending_id"})
        for choice in ("auto", "hi", "en", "bn"):
            res = pipeline.TurnResult(turn_id="t", ok=True, text="", language="en")
            pipeline.decide_reply(SimpleNamespace(turn_id="t", language=choice, conversation_id="snap", session_id="snap"), res)
            out[f"nothing_heard|{choice}"] = res.reply_text
    logging.disable(logging.NOTSET)
    snap["end_to_end"] = out


def build():
    snap = {}
    collect_dicts(snap_d := {})
    collect_collections(snap_c := {})
    snap["dicts"], snap["collections"] = snap_d, snap_c
    behaviour(snap)
    stt_requests(snap)
    agent_rules(snap)
    end_to_end(snap)
    return json.loads(json.dumps(norm(snap), ensure_ascii=False))


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                yield f"{path}/{k}: new key"
            elif k not in b:
                yield f"{path}/{k}: key gone"
            else:
                yield from diff(a[k], b[k], f"{path}/{k}")
    elif a != b:
        yield f"{path}: {str(a)[:70]!r} -> {str(b)[:70]!r}"


if __name__ == "__main__":
    first = build()
    again = build()
    stable = first == again
    if "--write" in sys.argv:
        FIXTURE.parent.mkdir(exist_ok=True)
        FIXTURE.write_text(json.dumps(first, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
        print(f"written {FIXTURE.name}: {len(first['dicts'])} dicts, {len(first['collections'])} word lists, "
              f"{len(first['end_to_end'])} end-to-end replies; deterministic={stable}")
        sys.exit(0 if stable else 1)
    saved = json.loads(FIXTURE.read_text(encoding="utf-8"))
    problems = list(diff(saved, first))
    print(f"{'PASS' if stable else 'FAIL'} two runs in one process give the same snapshot")
    print(f"{'PASS' if not problems else 'FAIL'} nothing differs from the saved snapshot "
          f"({len(first['dicts'])} dicts, {len(first['collections'])} word lists, {len(first['end_to_end'])} end-to-end replies)")
    for line in problems[:40]:
        print("   ", line)
    if len(problems) > 40:
        print(f"    ... and {len(problems) - 40} more")
    sys.exit(0 if stable and not problems else 1)
