"""
booking_voice.yes_no read the Bangla-script "ঠিক নেই" (not okay) as YES: ঠিক is a yes word, নেই was in no list.
The Bengali no list now also holds নেই and নাই. Only a short Bangla-script answer holding one of those two words
changes; every other input reads exactly as before (checked against a fixed list below).

Run from backend/: python -m tests.test_voice_booking_bn_no
"""
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import dotenv  # noqa: E402

dotenv.load_dotenv = lambda *a, **k: False
os.environ.setdefault("DATABASE_URL", "postgresql://fake:fake@127.0.0.1:1/fake")

from voice import booking_voice as BV  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


print("== the fix: a Bangla-script 'not' answer is never a yes")
for said in ("ঠিক নেই", "ঠিক নাই", "নেই", "নাই", "সঠিক নেই", "হ্যাঁ নেই", "ঠিক আছে নেই", "না ঠিক নেই", "আমার ওকে নেই"):
    check(f"yes_no({said!r}) -> no", BV.yes_no(said) == "no", BV.yes_no(said))
print("\n== unchanged: everything else reads exactly as it did")
UNCHANGED = {
    "ঠিক": "yes", "ঠিক আছে": "yes", "হ্যাঁ": "yes", "হ্যাঁ ঠিক আছে": "yes", "অবশ্যই": "yes", "ওকে": "yes", "চলবে": "yes",
    "না": "no", "নয়": "no", "ভুল": "no", "নাহ": "no", "না ঠিক নয়": "no", "বাতিল": "no", "থাক": "no",
    "আজ": None, "বুঝিনি": None, "দিন": None, "জানি না": "no",
    "haan": "yes", "ha": "yes", "yes": "yes", "ok": "yes", "thik": "yes", "theek hai": "yes", "sahi": "yes",
    "bilkul": "yes", "nahi": "no", "nahin": "no", "na": "no", "no": "no", "mat": "no", "galat": "no",
    "thik nei": "yes", "hyan": None, "dekhao": None,
    "हाँ": "yes", "नहीं": "no", "ठीक है": "yes", "सही": "yes", "गलत": "no", "ना": "no", "मत करो": "no",
    "ek do teen": None, "9876543210": None, "Rahul Sharma": None, "राहुल": None,
}
for said, want in UNCHANGED.items():
    check(f"yes_no({said!r}) -> {want}", BV.yes_no(said) == want, BV.yes_no(said))
print("\n== the same list is also used for phone digits and Tatkal")
check("phone digits: 'নেই' is filler, the digits are still read", BV.phone_digits("নেই 9 8 7 6 5 4 3 2 1 0") == "9876543210",
      BV.phone_digits("নেই 9 8 7 6 5 4 3 2 1 0"))
check("phone digits with an unknown word: still None", BV.phone_digits("আমার 9876543210 রাম") is None)
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
