"""
A language pack's words go into the SHARED word sets of the process, so a pack must never change how Hindi, English or
Bengali speech is read (Marathi shares Devanagari with Hindi; Roman spellings can be English words). This runs the
recognisers over hi / en / bn speech before and after installing EVERY pack and fails on any difference.

Corpus: every word and every sentence of the hi / en / bn replies and test fixtures, plus everyday short answers.

Run from backend/:  python -m tests.test_voice_lang_leak
"""
import importlib
import json
import os
import pkgutil
import re
import sys
from pathlib import Path

import tests.voice_route_harness as H  # noqa: F401  first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
from voice import agent, booking_voice as BV, confirm_words as CW, draft as D  # noqa: E402
from voice import bn_words as BN, lang_packs as LP, languages as L  # noqa: E402
from voice.text_utils import words  # noqa: E402
from trip_purpose import classify_purpose, is_purpose_skip  # noqa: E402

EXTRA = """ho ho gaya hai | हो गया | हो | हो सकता है | tum ho | kya ho raha hai | sari | saree | per day | per person | one per room
en route | no | ok | okay | yes | haan | nahi | theek hai | date change karo | when is it | ek aur | do log | teen din
मेरा नाम अनु है | नया ट्रिप | और बताओ | मत करो | रहने दो | बस | बस स्टैंड | कल बस से जाएंगे | होटल दिखाओ | चलो
what is the plan | book a hotel | show the map | save this place | my name is Per Olsen | add 500 for food
আমি যাব | হ্যাঁ | না | থাক | আর কিছু না | kal chalte hain | aaj ka plan | aane wala trip | oru | vera level | um | uh | hmm | mm
Anna Mathew | Ben Paul | Per Olsen | mera naam Anna hai | Roshan Jha 24 | रोहन बाईस साल | my name is Thambi Raja
flight aur hotel | morning flight | 3AC | two rooms | IndiGo | window seat | change the phone number
बुक करा दो | होटल करा दीजिए | सात बजे | बारा बजे | कोई परवा नहीं | मी टू | तर क्या | नवा होटल | सहा नहीं जाता | चालू करो | बरा लगा | खर्च बताओ | पुढे क्या | गाड़ी थांबा""".replace("\n", " | ")



def day_offset(text):
    """A day word -> 0 / 1 / 2, or None (the packs add their words to BN_DAY_WORDS)."""
    ws = words(str(text or ""))
    return BN.BN_DAY_WORDS.get(ws[0]) if len(ws) == 1 else None


def corpus():
    out = set()
    for name in ("voice_lang_snapshot.json", "voice_lang_golden.json", "cost_guard_eval.json"):
        path = BACKEND / "tests" / "fixtures" / name
        if path.exists():
            def walk(o):
                if isinstance(o, dict):
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
                elif isinstance(o, str):
                    out.add(o[:300])
            walk(json.loads(path.read_text(encoding="utf-8")))
    out.update(s.strip() for s in EXTRA.split("|") if s.strip())
    singles = set()
    for s in out:
        singles.update(words(s))
    return sorted(out | singles)


def read(text):
    toks = BV.tokens(text)
    short = len(text) < 80
    return (agent.yes_or_no(text), BV.yes_no(text), BV.is_cancel(text), CW.is_positive_confirmation(text),
            D.parse_int(text), D.parse_budget(text) if len(text) < 40 else None, D.is_not_a_city(text), BV.numbers_in(toks),
            BV.is_decide(toks), BN.month(text), day_offset(text),
            str(classify_purpose(text)) if short else None, is_purpose_skip(text),
            str(BV.name_and_age(text)) if short else None, BV.services_in(toks), str(BV.airlines_in(toks)),
            BV.parse_part(text), BV.phone_digits(text), str(BV._time_value(toks)), BV._rooms_value(toks),
            str(BV.name_fix(text, "review")) if short else None)


def safe(text):
    try:
        return read(text)
    except Exception as err:
        return ("error", type(err).__name__)


texts = corpus()
before = {t: safe(t) for t in texts}
codes = sorted(m.name for m in pkgutil.iter_modules([str(BACKEND / "voice" / "lang_packs")]) if not m.name.startswith("_"))
only = [a for a in sys.argv[1:] if not a.startswith("-")]
for code in only or codes:
    LP.install(code)
after = {t: safe(t) for t in texts}
diff = [(t, before[t], after[t]) for t in texts if before[t] != after[t]]
print(f"{len(texts)} hi / en / bn inputs; packs installed: {only or codes}")
for t, b, a in diff[:40]:
    print("  CHANGED", repr(t[:60]), [(i, x, y) for i, (x, y) in enumerate(zip(b, a)) if x != y])
print(("FAIL " if diff else "PASS ") + f"installing the packs changes how {len(diff)} hi / en / bn input(s) are read")
sys.exit(1 if diff else 0)
