"""
Every pack language that has a CHECKS list, through the REAL code with ALL packs installed together (so two packs that
read one word differently fail here): yes / no / cancel, numbers, months, day words, the beta gate through
/internal/voice/turn, hidden with an empty VOICE_BETA_LANGUAGES. (Tamil has its own longer test: test_voice_lang_tamil.py.)

No real STT, TTS, AI or network call. Run from backend/:  python -m tests.test_voice_lang_packs [code ...]
"""
import os
import sys
from datetime import date
from pathlib import Path

import tests.voice_route_harness as H  # first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND / "livekit_voice"))
os.environ["VOICE_BETA_LANGUAGES"] = ""      # set but empty: every beta language off

from voice import agent, booking_voice as BV, bn_words as BN, confirm_words as CW, draft as D, languages as L  # noqa: E402
from voice import lang_packs as LP  # noqa: E402
from voice.text_utils import words  # noqa: E402

results = []



def day_offset(text):
    """A day word -> 0 / 1 / 2, or None (the packs add their words to BN_DAY_WORDS)."""
    ws = words(str(text or ""))
    return BN.BN_DAY_WORDS.get(ws[0]) if len(ws) == 1 else None


def check(name, cond, detail=""):
    results.append(bool(cond))
    if not cond or "-v" in sys.argv:
        print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


CODES = [c for c, lang in dict.items(L.LANGUAGES) if lang.pack and hasattr(LP.pack_module(c), "CHECKS")]
ONLY = [a for a in sys.argv[1:] if not a.startswith("-")] or CODES
check("hidden: no pack language is visible with an empty VOICE_BETA_LANGUAGES", not any(c in L.LANGUAGES for c in CODES))
os.environ["VOICE_BETA_LANGUAGES"] = ",".join(CODES)
for code in [c for c, lang in dict.items(L.LANGUAGES) if lang.pack]:
    check(f"{code}: installs", LP.install(code))

for code in ONLY:
    pack, lang = LP.pack_module(code), L.LANGUAGES[code]
    c, lo, hi = pack.CHECKS, *lang.script
    for s in c["yes"]:
        check(f"{code} yes {s!r}", BV.yes_no(s) == "yes", BV.yes_no(s))
    for s in c["yes"][:3]:
        check(f"{code} yes {s!r}: agent.yes_or_no + confirm_words",
              agent.yes_or_no(s) == "yes" and CW.is_positive_confirmation(s), agent.yes_or_no(s))
    for s in c["no"]:
        check(f"{code} no {s!r}", BV.yes_no(s) == "no" and not CW.is_positive_confirmation(s), BV.yes_no(s))
    for s in c["cancel"]:
        check(f"{code} cancel {s!r}", BV.is_cancel(s))
    for s in c["yes"][:3] + c["no"][:3]:
        check(f"{code} {s!r} is not a cancel", not BV.is_cancel(s))
    for s in c["unknown"]:
        check(f"{code} unrecognised {s!r}", agent.yes_or_no(s) is None and BV.yes_no(s) is None and not BV.is_cancel(s),
              (agent.yes_or_no(s), BV.yes_no(s), BV.is_cancel(s)))
    for s, n in c["numbers"]:
        check(f"{code} number {s!r} = {n}", D.parse_int(s) == n and BV.numbers_in(BV.tokens(s)) == [n],
              (D.parse_int(s), BV.numbers_in(BV.tokens(s))))
    for s, n in c["budget"]:
        check(f"{code} budget {s!r} = {n}", D.parse_budget(s) == n, D.parse_budget(s))
    for s, m in c["months"]:
        check(f"{code} month {s!r} = {m}", D._said_parts({"start_day": "25", "start_month": s}, "start") == (25, m, None),
              D._said_parts({"start_day": "25", "start_month": s}, "start"))
    for s, off in c["days"]:
        check(f"{code} day word {s!r} = {off}", day_offset(s) == off, day_offset(s))
    check(f"{code} no children {c['zero']!r} = 0", D.parse_int(c["zero"]) == 0, D.parse_int(c["zero"]))
    check(f"{code} 'I don't know' is not a city: {c['not_city']!r}", D.is_not_a_city(c["not_city"]))
    said = D.say_date(date(2026, 12, 5), code)
    check(f"{code} say_date is in its own script", any(lo <= ord(ch) <= hi for ch in said), said)
    question = D.question_for(["start_date", "end_date"], code)
    check(f"{code} a question is asked in its own script", any(lo <= ord(ch) <= hi for ch in question), question)

# ---- the beta gate
H.seed_trips()
R = H.fake_redis
_n = [0]


def conv():
    _n[0] += 1
    return f"voice-pk-{_n[0]}"


def llm():
    H.LLM["fn"] = lambda messages: {"content": "ok.", "tool_calls": []}
    H.LLM["calls"], H.LLM["last"] = 0, None


def turn(client, text, cid, code):
    return H.post_turn(client, H.turn_body(conversation_id=cid, text=text, language=L.LANGUAGES[code].tts_code,
                                           voice_language=code, trip_id=...)).json()


def pending(cid):
    agent.save_pending(R, H.OWNER, cid, [{"type": "map_focus", "lat": 26.9, "lng": 75.8, "name": "Hawa Mahal"},
                                         {"type": "navigate", "to": "/map"}])


with H.TestClient(H.app) as client:
    for code in ONLY:
        pack, lang = LP.pack_module(code), L.LANGUAGES[code]
        c, lo, hi = pack.CHECKS, *lang.script
        for said in c["unknown"][:2]:
            cid = conv()
            pending(cid)
            llm()
            b = turn(client, said, cid, code)
            check(f"{code} gate: {said!r} is asked again, nothing runs, no model call",
                  b["reply"]["action"] == "unclear" and not b["reply"].get("ui_actions") and H.LLM["calls"] == 0,
                  (b["reply"]["action"], H.LLM["calls"]))
            check(f"{code} gate: the re-ask is in its own script",
                  any(lo <= ord(ch) <= hi for ch in b["reply"].get("reply_text", "")), b["reply"].get("reply_text"))
        for said in c["yes"][:2]:
            cid = conv()
            pending(cid)
            llm()
            b = turn(client, said, cid, code)
            check(f"{code} gate: yes {said!r} runs the open question",
                  any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])
        for said in c.get("alias_yes", []):         # answered through the pack's ALIASES (this language only)
            cid = conv()
            pending(cid)
            llm()
            b = turn(client, said, cid, code)
            check(f"{code} gate: {said!r} is a yes on a {code} turn",
                  any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])
            cid = conv()
            pending(cid)
            llm()
            b = H.post_turn(client, H.turn_body(conversation_id=cid, text=said, language="hi-IN", voice_language="hi",
                                                trip_id=...)).json()
            check(f"{code}: the same {said!r} on a Hindi turn is NOT a yes",
                  not any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])
        for said in c["no"][:2]:
            cid = conv()
            pending(cid)
            llm()
            b = turn(client, said, cid, code)
            check(f"{code} gate: no {said!r} is understood, nothing runs", b["reply"]["action"] != "unclear"
                  and not any(a.get("type") == "map_focus" for a in b["reply"].get("ui_actions") or []), b["reply"])

print(f"{ONLY}: " + (f"{results.count(False)} of {len(results)} check(s) failed" if False in results
                     else f"All {len(results)} checks passed"))
sys.exit(1 if False in results else 0)
