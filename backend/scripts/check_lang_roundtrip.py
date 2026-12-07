"""
Round trip for a pack language: speak its test phrases with Sarvam TTS (the language's voice), send that audio to Sarvam
STT pinned to the language (codemix), and see whether OUR code understands what comes back. PAID (2 Sarvam calls per
phrase): runs only with --yes. No audio is written anywhere.

It checks the language pin and the code path. It does NOT check the quality of the language: a machine voice read by
a machine says nothing about whether a native speaker would phrase it that way or be understood.

Run from backend/ with the backend venv:
  venv\\Scripts\\python -m scripts.check_lang_roundtrip ta          (shows the phrases and the call count)
  venv\\Scripts\\python -m scripts.check_lang_roundtrip ta --yes    (makes the calls)
"""
import io
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
sys.path.insert(0, str(BACKEND / "livekit_voice"))


def understood(kind, expected, heard, lang):
    from voice import booking_voice as BV, bn_words as BN, draft as D
    toks = BV.tokens(heard)
    if kind in ("yes", "no"):
        got = BV.yes_no(heard)
        return got == kind, got
    if kind == "cancel":
        return BV.is_cancel(heard), BV.is_cancel(heard)
    numbers = BV.numbers_in(toks)
    if D.parse_int(heard) is not None:
        numbers.append(D.parse_int(heard))
    if kind == "number":
        return expected in numbers, numbers
    if kind == "date":
        months = [m for m in (BN.month(t) for t in toks) if m]
        return expected[0] in numbers and expected[1] in months, (numbers, months)
    return BV.yes_no(heard) is None and not BV.is_cancel(heard), "free text (goes to the model)"


def to_16k(pcm: bytes, rate: int) -> bytes:
    """The STT request is 16 kHz mono; the spoken reply is usually 24 kHz."""
    if rate == 16000:
        return pcm
    import audioop
    return audioop.ratecv(pcm, 2, 1, rate, 16000, None)[0]


def main(argv) -> int:
    codes = [a for a in argv if not a.startswith("-")]
    if len(codes) != 1 or any(a.startswith("-") and a not in ("--yes", "--help") for a in argv) or "--help" in argv:
        print(__doc__)
        return 0 if "--help" in argv else 2
    code = codes[0]
    from dotenv import load_dotenv
    load_dotenv(BACKEND / ".env")
    os.environ["VOICE_BETA_LANGUAGES"] = code
    from voice import lang_packs, languages
    installed = lang_packs.install(code)                # imports server modules, which re-read backend/.env ...
    os.environ["VOICE_BETA_LANGUAGES"] = code           # ... so the settings are set again afterwards
    if not installed:
        print(f"no pack for {code!r}. No Sarvam call was made.")
        return 2
    phrases = lang_packs.pack_module(code).ROUNDTRIP
    entry = languages.LANGUAGES[code]
    if "--yes" not in argv:
        print(f"Would make {2 * len(phrases)} Sarvam call(s) for {code} ({entry.speaker}). Nothing was made. Add --yes.")
        for kind, text, _ in phrases:
            print(f"  {kind:7} {text}")
        return 0
    import stt_compare
    import tts_live
    calls, good = 0, 0
    print(f"{code}: voice={entry.speaker} pin={entry.sarvam_stt_code} sample_rate={tts_live.sample_rate()}")
    for kind, text, expected in phrases:
        speech = tts_live.synthesize(text, entry.tts_code)
        calls += 1
        if speech.error or not speech.pcm:
            print(f"  FAIL {kind:7} tts: {speech.error}  said={text}")
            continue
        calls += 1
        try:
            res = stt_compare.sarvam_stt(to_16k(speech.pcm, speech.sample_rate), entry.sarvam_stt_code)
        except Exception as err:
            print(f"  FAIL {kind:7} stt: {err}  said={text}")
            continue
        ok, got = understood(kind, expected, lang_packs.alias(code, res["text"]) if kind in ("yes", "no") else res["text"], code)
        good += ok
        print(f"  {'PASS' if ok else 'FAIL'} {kind:7} said={text!r} heard={res['text']!r} language={res['language']} parsed={got}")
    print(f"{code}: {good}/{len(phrases)} understood; sarvam_calls={calls}")
    return 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    sys.exit(main(sys.argv[1:]))
