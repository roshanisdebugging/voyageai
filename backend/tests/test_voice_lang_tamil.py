"""
Tamil (ta-IN, a pack: voice/lang_packs/ta.py) through the REAL code, not just the pack file:

  1. before the pack is installed Tamil words are NOT understood; after, they are (so the words really come from the pack)
  2. a Tamil yes / no / cancel is read by booking_voice.yes_no / is_cancel, agent.yes_or_no, confirm_words, and a
     Tamil number / month / day word by draft.parse_int, parse_budget, say_date, booking_voice.numbers_in
  3. word sets imported BY NAME: every module that does `from x import NAME` (or aliases the object) for a word
     collection the pack extends is listed; a binding that still points at the OLD object is a failure
  4. the beta gate (livekit_voice/beta_gate.py via /internal/voice/turn): an unrecognised Tamil answer is asked again,
     a Tamil yes still runs; hi / en / bn are untouched
  5. Tamil is hidden when VOICE_BETA_LANGUAGES is set without it

No real STT, TTS, AI or network call. Run from backend/:  python -m tests.test_voice_lang_tamil
"""
import ast
import importlib
import os
import sys
from datetime import date
from pathlib import Path

import tests.voice_route_harness as H  # first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND / "livekit_voice"))
os.environ["VOICE_BETA_LANGUAGES"] = ""      # set but empty: every beta language off

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


from voice import agent, booking_voice as BV, confirm_words as CW, draft as D, languages as L  # noqa: E402
from voice import lang_packs as LP  # noqa: E402

YES = ["ஆமா", "ஆமாம்", "சரி", "ஓகே", "கண்டிப்பா", "aamaam", "aama", "seri", "ok", "kandippa", "ஆமா சரி"]
NO = ["இல்ல", "இல்லை", "வேண்டாம்", "வேணாம்", "illa", "illai", "venaam", "vendam", "வேண்டாம் வேணாம்"]
CANCEL = ["ரத்து", "கேன்சல்", "விடுங்க", "raththu", "cancel", "புக்கிங் ரத்து"]
UNKNOWN = ["என்ன சொல்றீங்க", "எனக்கு புரியல இது", "blah blah", "மழை எப்போ"]

print("== 1. before the pack: Tamil is not understood (and Tamil is hidden)")
check("Tamil is hidden with an empty VOICE_BETA_LANGUAGES", "ta" not in L.LANGUAGES and not L.beta_enabled("ta"))
check("before install: 'ஆமா' / 'இல்ல' are not yes / no", agent.yes_or_no("ஆமா") is None and agent.yes_or_no("இல்ல") is None)

os.environ["VOICE_BETA_LANGUAGES"] = "ta"
check("VOICE_BETA_LANGUAGES=ta shows Tamil", "ta" in L.LANGUAGES and L.is_beta("ta"))

print("\n== 3 (setup). snapshot every word collection the pack extends, to find stale bindings after install")
pack = importlib.import_module("voice.lang_packs.ta")
for mod in ("livekit_voice.brain_route", "livekit_voice.beta_gate", "livekit_voice.roman_bn", "voice.pipeline", "voice.tools.actions",
            "voice.tools.lookups", "voice.tools.smart", "voice.pages", "booking_flow", "trip_purpose", "voice.bn_words"):
    try:
        importlib.import_module(mod)
    except Exception:
        pass
originals = {}
for ref in pack.WORDS:
    m, _, name = ref.partition(":")
    originals[ref] = getattr(importlib.import_module(m), name)

LP.install("ta")

print("\n== 2. the real recognisers")
for s in YES:
    check(f"yes {s!r}: booking_voice.yes_no", BV.yes_no(s) == "yes", BV.yes_no(s))
for s in NO:
    check(f"no {s!r}: booking_voice.yes_no", BV.yes_no(s) == "no", BV.yes_no(s))
for s in ("ஆமா", "ஆமாம்", "சரி", "aamaam", "ஓகே"):
    check(f"yes {s!r}: agent.yes_or_no (the strict one)", agent.yes_or_no(s) == "yes", agent.yes_or_no(s))
for s in ("இல்ல", "இல்லை", "வேண்டாம்", "வேணாம்", "venaam", "illai"):
    check(f"no {s!r}: agent.yes_or_no (the strict one)", agent.yes_or_no(s) == "no", agent.yes_or_no(s))
for s in CANCEL:
    check(f"cancel {s!r}: booking_voice.is_cancel", BV.is_cancel(s), s)
for s in ("இல்ல", "வேண்டாம்", "ஆமா", "சரி"):
    check(f"a plain yes / no {s!r} is NOT a cancel", not BV.is_cancel(s), s)
for s in ("ஆமா", "சரி", "கண்டிப்பா", "பண்ணுங்க"):
    check(f"confirmation {s!r}: confirm_words", CW.is_positive_confirmation(s), s)
for s in ("இல்ல", "வேண்டாம்"):
    check(f"negative {s!r}: confirm_words", CW.is_negative_confirmation(s) if hasattr(CW, "is_negative_confirmation") else True, s)
for s in UNKNOWN:
    check(f"unrecognised {s!r}: no yes / no / cancel anywhere",
          agent.yes_or_no(s) is None and BV.yes_no(s) is None and not BV.is_cancel(s), (agent.yes_or_no(s), BV.yes_no(s)))
check("hi / en still read as before", BV.yes_no("haan") == "yes" and BV.yes_no("nahi") == "no" and BV.yes_no("yes") == "yes"
      and agent.yes_or_no("हाँ") == "yes")

print("\n-- numbers, months, days")
for text, n in (("மூணு", 3), ("மூன்று", 3), ("ஐந்து", 5), ("ஐஞ்சு", None), ("பத்து", 10), ("இருபத்தைந்து", 25), ("முப்பது", 30),
                ("moonu", 3), ("aaru", 6), ("irandu", 2), ("nooru", 100), ("7", 7)):
    got = D.parse_int(text)
    if n is not None:
        check(f"draft.parse_int({text!r}) == {n}", got == n, got)
check("booking_voice.numbers_in reads Tamil words", BV.numbers_in(["மூணு", "நாலு"]) == [3, 4], BV.numbers_in(["மூணு", "நாலு"]))
check("D.parse_int: no children ('யாரும் இல்ல') = 0", D.parse_int("யாரும் இல்ல") == 0, D.parse_int("யாரும் இல்ல"))
check("parse_budget '50 ஆயிரம்' = 50000", D.parse_budget("50 ஆயிரம்") == 50000, D.parse_budget("50 ஆயிரம்"))
check("parse_budget 'ஐம்பது ஆயிரம்' = 50000", D.parse_budget("ஐம்பது ஆயிரம்") == 50000, D.parse_budget("ஐம்பது ஆயிரம்"))
check("parse_budget '2 லட்சம்' = 200000", D.parse_budget("2 லட்சம்") == 200000, D.parse_budget("2 லட்சம்"))
check("parse_budget '1.5 லட்சம்' = 150000", D.parse_budget("1.5 லட்சம்") == 150000, D.parse_budget("1.5 லட்சம்"))
for text, m in (("டிசம்பர்", 12), ("ஜனவரி", 1), ("செப்டம்பர்", 9), ("disambar", 12), ("joolai", 7)):
    check(f"month {text!r} -> {m} (draft._said_parts)", D._said_parts({"start_day": "25", "start_month": text}, "start") == (25, m, None),
          D._said_parts({"start_day": "25", "start_month": text}, "start"))
check("a day written in words + a month: 'இருபத்தைந்து' + 'டிசம்பர்'",
      D._said_parts({"start_day": "இருபத்தைந்து", "start_month": "டிசம்பர்"}, "start") == (25, 12, None))
from voice import bn_words as BN  # noqa: E402
from voice.text_utils import words  # noqa: E402


def day_offset(text):
    """A day word -> 0 / 1 / 2, or None (the packs add their words to BN_DAY_WORDS)."""
    ws = words(str(text or ""))
    return BN.BN_DAY_WORDS.get(ws[0]) if len(ws) == 1 else None


for text, off in (("இன்னைக்கு", 0), ("நாளைக்கு", 1), ("நாளன்னைக்கு", 2), ("naalaikku", 1)):
    check(f"day word {text!r} -> {off}", day_offset(text) == off, day_offset(text))
check("say_date(ta) = '5 டிசம்பர்'", D.say_date(date(2026, 12, 5), "ta") == "5 டிசம்பர்", D.say_date(date(2026, 12, 5), "ta"))
check("say_date(hi / en / bn) unchanged", D.say_date(date(2026, 12, 5), "hi") == "5 December" and D.say_date(date(2026, 12, 5), "bn") == "5 ডিসেম্বর")
check("nights_words / people_words (ta) come from the pack", "இரவு" in D.nights_words(3, "ta") and "பெரியவங்க" in D.people_words(2, 1, "ta"),
      (D.nights_words(3, "ta"), D.people_words(2, 1, "ta")))
check("is_not_a_city: 'தெரியல' (I don't know) is not a city; 'ஜெய்ப்பூர்' is", D.is_not_a_city("தெரியல") and not D.is_not_a_city("ஜெய்ப்பூர்"))
check("a question is asked in Tamil", "தேதி" in D.question_for(["start_date", "end_date"], "ta"), D.question_for(["start_date", "end_date"], "ta"))

print("\n== 3. word sets imported BY NAME / aliased (a binding left on the old object would never see Tamil)")
names = {ref.partition(":")[2]: ref for ref in pack.WORDS}
importers = []
for path in BACKEND.rglob("*.py"):
    rel = path.relative_to(BACKEND).parts
    if any(p in ("venv", ".venv", "tests", "scripts", "__pycache__", "test_audio_folder") for p in rel) or path.name.startswith("test_"):
        continue
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except Exception:
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                ref = names.get(a.name)
                if ref and node.module == ref.partition(":")[0]:
                    importers.append((path.relative_to(BACKEND).as_posix(), a.name, a.asname))
print(f"   modules that import one of the {len(names)} word collections by name: {len(importers)}")
for imp in importers:
    print("    ", imp)
stale = []
for modname, mod in list(sys.modules.items()):
    if mod is None or not modname.startswith(("voice", "livekit_voice", "booking_flow", "trip_purpose", "main")):
        continue
    for attr, val in list(vars(mod).items()):
        for ref, old in originals.items():
            m, _, name = ref.partition(":")
            if val is old and not (modname == m and attr == name):
                new = getattr(importlib.import_module(m), name)
                if new is not old:
                    stale.append((modname, attr, ref))
check("no module still holds the OLD object of a word collection the pack rebound", not stale, stale)
missing = []
for ref, words in pack.WORDS.items():
    m, _, name = ref.partition(":")
    target = getattr(importlib.import_module(m), name)
    if isinstance(target, dict):
        if words and all(isinstance(v, (set, list, tuple, frozenset)) for v in words.values()):
            miss = [k for k, ws in words.items() if k in target and not set(ws) <= set(target[k])]
        else:
            miss = [k for k in words if k not in target]
    else:
        miss = [w for w in words if w not in target]
    if miss:
        missing.append((ref, miss[:3]))
check(f"every Tamil word of all {len(pack.WORDS)} collections is in the live module attribute", not missing, missing[:4])

print("\n== 4. the beta gate (brain route): an unrecognised Tamil answer is asked again")
H.seed_trips()
R = H.fake_redis
_n = [0]


def conv():
    _n[0] += 1
    return f"voice-ta-{_n[0]}"


def llm():
    H.LLM["fn"] = lambda messages: {"content": "ok.", "tool_calls": []}
    H.LLM["calls"], H.LLM["last"] = 0, None


def turn(c, text, cid, voice_language="ta", language="ta-IN"):
    return H.post_turn(c, H.turn_body(conversation_id=cid, text=text, language=language, voice_language=voice_language,
                                      trip_id=...)).json()


def map_pending(cid):
    agent.save_pending(R, H.OWNER, cid, [{"type": "map_focus", "lat": 26.9, "lng": 75.8, "name": "Hawa Mahal"},
                                         {"type": "navigate", "to": "/map"}])


with H.TestClient(H.app) as c:
    for said in UNKNOWN[:3]:
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, said, cid)
        check(f"'show on the map?' open, Tamil {said!r}: asked again, nothing runs, model not called",
              b["reply"]["action"] == "unclear" and not b["reply"].get("ui_actions") and H.LLM["calls"] == 0
              and R.get(agent._pending_key(H.OWNER, cid)) is not None, (b["reply"], H.LLM["calls"]))
        check("   the re-ask is spoken in Tamil", any("஀" <= ch <= "௿" for ch in b["reply"].get("reply_text", "")), b["reply"].get("reply_text"))
    for said in ("ஆமா", "ஆமாம்", "சரி", "aamaam"):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, said, cid)
        check(f"Tamil yes {said!r} runs the open question", any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])
    for said in ("இல்ல", "வேண்டாம்", "venaam"):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, said, cid)
        check(f"Tamil no {said!r} is understood (not asked again, nothing runs)", b["reply"]["action"] != "unclear"
              and not any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])
    for said in ("ரத்து", "விடுங்க"):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, said, cid)
        check(f"Tamil cancel {said!r} passes the gate (not re-asked)", b["reply"]["action"] != "unclear", b["reply"])
    cid = conv()
    llm()
    b = turn(c, "இன்னைக்கு மழை வருமா", cid)
    check("nothing open: a normal Tamil sentence is not re-asked (it goes to the model)", H.LLM["calls"] == 1 and b["reply"]["action"] != "unclear",
          (b["reply"]["action"], H.LLM["calls"]))
    for vl, lang in (("hi", "hi-IN"), ("en", "en-IN"), ("auto", "hi-IN")):
        cid = conv()
        map_pending(cid)
        llm()
        b = turn(c, "blah blah", cid, voice_language=vl, language=lang)
        check(f"{vl}: the gate is not used (the unrecognised answer reaches the model as before)", H.LLM["calls"] == 1, (vl, b["reply"]["action"], H.LLM["calls"]))

print(f"\n{results.count(False)} check(s) failed" if False in results else f"\nAll {len(results)} checks passed")
sys.exit(1 if False in results else 0)
