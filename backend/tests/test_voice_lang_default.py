"""The beta languages are on by default (voice/languages.DEFAULT_BETA_LANGUAGES): the default list is exactly the eight,
VOICE_BETA_LANGUAGES replaces it, an empty value turns them all off, and hi / en / bn read the same in all three cases.
(That tap-to-talk never lists or sends them is the frontend's job: frontend/tests/voiceLanguage.test.mjs.)
No network, no database, no .env of this machine.   python -m tests.test_voice_lang_default
"""
import os
import re
import sys
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))
os.environ.pop("VOICE_BETA_LANGUAGES", None)

from dotenv import load_dotenv  # noqa: E402
from voice import languages as L  # noqa: E402
from voice import tts  # noqa: E402
from voice.lang import detect_lang  # noqa: E402

FAILED = []
EIGHT = ["ta", "ml", "te", "kn", "mr", "gu", "pa", "od"]
BASE = ["hi", "en", "bn"]


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        FAILED.append(name)


def setting(value):
    if value is None:
        os.environ.pop("VOICE_BETA_LANGUAGES", None)
    else:
        os.environ["VOICE_BETA_LANGUAGES"] = value


def visible():
    return [c for c in L.LANGUAGES if c not in BASE]


def stt_pin(choice):
    """The STT code of a chosen language as a list, or None for auto."""
    lang = L.chosen(choice)
    return [lang.stt_code] if lang is not None else None


def base_view():
    """Everything the voice code reads about hi / en / bn and about auto."""
    out = {c: (repr(L.entry(c)), L.normalize_choice(c), L.tkey(c), stt_pin(c), L.tts_code(c), L.speaker(c),
               L.sarvam_stt_code(c), L.reply_rule(c), L.script_range(c), L.is_beta(c), tts.sarvam_language(c)) for c in BASE}
    out["auto"] = (L.normalize_choice("auto"), stt_pin("auto"), L.speaker("auto"), L.sarvam_stt_code("auto"),
                   L.tts_code("auto"), L.reply_rule("auto"))
    out["codes"] = [(c, tts.sarvam_language(c), L.speaker_for_tts_code(c)) for c in ("hi", "ur", "en", None, "hi-IN", "en-IN", "bn-IN")]
    return out


setting(None)
check("default: unset shows exactly the eight", visible() == EIGHT and L.DEFAULT_BETA_LANGUAGES == ",".join(EIGHT), visible())
check("default: each is beta, LiveKit-only, with its own pin and voice",
      all((e := L.entry(c)) and e.beta and e.livekit_only and e.sarvam_stt_code == f"{c}-IN" and e.speaker for c in EIGHT))
unset = base_view()

setting("ta, MR")
check("override: an env value replaces the list", visible() == ["ta", "mr"], visible())
check("override: a language left out is unknown", L.normalize_choice("ml") == "auto" and L.entry("ml") is None)
override = base_view()

setting("")
check("empty: every beta language is off", visible() == [] and all(L.normalize_choice(c) == "auto" for c in EIGHT), visible())
empty = base_view()

check("hi / en / bn and auto read the same with the default, an override and off", unset == override == empty,
      [k for k in empty if not unset[k] == override[k] == empty[k]])

# The kill switch as it is really set: a line in a .env file.
with tempfile.TemporaryDirectory() as folder:
    env_file = Path(folder) / ".env"
    env_file.write_text("VOICE_BETA_LANGUAGES=\n", encoding="utf-8")
    setting(None)
    load_dotenv(env_file, override=True)
    check("empty: `VOICE_BETA_LANGUAGES=` in a .env file turns them off", visible() == [], visible())

# voice.env.example must not hand anyone the kill switch when its lines are copied.
example = (BACKEND / "livekit_voice" / "voice.env.example").read_text(encoding="utf-8")
check("voice.env.example documents the setting but leaves it commented out",
      "VOICE_BETA_LANGUAGES" in example and not re.search(r"^\s*VOICE_BETA_LANGUAGES=", example, re.M))

# Auto mode: the reply language comes from the reply's words, which is never a beta language.
setting(None)
words = ["ஆமாம்", "അതെ", "అవును", "ಹೌದು", "होय चालेल", "હા ચાલશે", "ਹਾਂ ਜੀ", "ହଁ ଠିକ ଅଛି", "haan theek hai", "yes please"]
check("auto: the reply language stays hi or en whatever was said",
      all(detect_lang(w, hint) in ("hi", "en") for w in words for hint in EIGHT + ["hi", "en", None]))

# The frontend keeps the same list.
ts = (BACKEND.parent / "frontend" / "src" / "voice" / "voiceLanguage.ts").read_text(encoding="utf-8")
found = re.search(r"DEFAULT_BETA_LANGUAGES = '([^']*)'", ts)
check("the frontend's default list is the same", bool(found) and found.group(1) == L.DEFAULT_BETA_LANGUAGES)

print("\nAll checks passed" if not FAILED else f"\n{len(FAILED)} check(s) failed")
sys.exit(1 if FAILED else 0)
