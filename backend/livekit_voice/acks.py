"""Cached acknowledgements ("Ek second."): played only when the brain has not answered ACK_AFTER_S after a turn
starts (see agent.BrainTurns / Speaker.ack). The audio is made ONCE with Sarvam by make_acks.py and kept in
ack_cache/ (gitignored); a session only reads the files, so a turn never costs a TTS call.

Each file name carries a hash of everything that changes the sound (text, language, speaker, model, pace, sample
rate): change the voice and the old files simply don't match any more; the agent then logs "no ack for <lang>" and
plays none until make_acks.py is run again. Leading / trailing silence is trimmed so the ack is as short as possible.

The Hindi text is gender-neutral on purpose ("Dekhta hoon" / "Dekhti hoon" depend on the voice). Override any text
with ACK_TEXT_HI / ACK_TEXT_EN / ACK_TEXT_BN (then run make_acks.py again).

Step 9: the pre-made LINES the agent says when something fails (STT down, the backend / LLM down, the session's STT
limit), made and stored the same way (line-<name>-<lang>-<hash>.pcm), so a failure never needs a TTS call (TTS may be
the thing that is down). Gender-neutral wording too. Override with LINE_<NAME>_<LANG> (e.g. LINE_STT_FAILED_HI).
`python make_acks.py --list` prints every text and which files exist, without calling Sarvam.
"""
import hashlib
import logging
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

import tts_live

logger = logging.getLogger("cruiser-agent")
CACHE = Path(__file__).parent / "ack_cache"
DEFAULT_TEXTS = {"hi": ("hi-IN", "Ek second."), "en": ("en-IN", "One moment."), "bn": ("bn-IN", "এক সেকেন্ড।")}
TRIM_LEVEL = 300          # |sample| below this at either end counts as silence
TRIM_KEEP_S = 0.03        # silence kept at each end after trimming (no click)
MAX_ACK_S = 1.2           # a longer ack is refused by make_acks.py (it would make the cut-off happen too often)
MAX_LINE_S = 9.0          # a longer failure line is refused (pick a shorter text)
# name -> {lang: (Sarvam language code, text)}. Shown to the owner before generating (Sarvam calls).
DEFAULT_LINES = {
    "stt_failed": {      # the first speech-to-text failure in a row
        "hi": ("hi-IN", "Maaf kijiye, aawaz saaf nahi aayi. Ek baar phir boliye."),
        "en": ("en-IN", "Sorry, that didn't come through clearly. Please say it again."),
        "bn": ("bn-IN", "দুঃখিত, কথাটা পরিষ্কার শোনা যায়নি। আরেকবার বলুন।"),
    },
    "backend_failed": {  # the brain (backend or LLM) failed; the session goes on
        "hi": ("hi-IN", "Maaf kijiye, abhi jawab nahi mil raha. Thodi der mein phir koshish kijiye."),
        "en": ("en-IN", "Sorry, there's no answer right now. Please try again in a moment."),
        "bn": ("bn-IN", "দুঃখিত, এখন উত্তর পাওয়া যাচ্ছে না। একটু পরে আবার চেষ্টা করুন।"),
    },
    "stt_limit": {       # the session's speech-to-text limit was reached; the session ends after this line
        "hi": ("hi-IN", "Is session ki seema poori ho gayi, mic band ho raha hai. Thodi der baad phir shuru kijiye."),
        "en": ("en-IN", "This voice session has reached its limit, so the mic is turning off. Please start again later."),
        "bn": ("bn-IN", "এই সেশনের সীমা পূর্ণ হয়েছে, তাই মাইক বন্ধ হচ্ছে। একটু পরে আবার শুরু করুন।"),
    },
}


def _pack_languages():
    """(code, Language, pack) of every language added by a pack (voice/lang_packs/<code>.py); none for hi / en / bn."""
    from voice import lang_packs
    from voice.languages import LANGUAGES
    for code, lang in LANGUAGES.items():
        pack = lang_packs.pack_module(code) if lang.pack else None
        if pack is not None:
            yield code, lang, pack


def texts() -> Dict[str, Tuple[str, str]]:
    out = {}
    for lang, (code, text) in DEFAULT_TEXTS.items():
        out[lang] = (code, (os.getenv(f"ACK_TEXT_{lang.upper()}") or text).strip())
    for lang, entry, pack in _pack_languages():      # a pack's ACK line, in its own language's voice
        if getattr(pack, "ACK", None):
            out[lang] = (entry.tts_code, (os.getenv(f"ACK_TEXT_{lang.upper()}") or pack.ACK).strip())
    return out


def line_texts() -> Dict[str, Dict[str, Tuple[str, str]]]:
    """{name: {lang: (code, text)}} with any LINE_<NAME>_<LANG> override."""
    out = {name: {lang: (code, (os.getenv(f"LINE_{name.upper()}_{lang.upper()}") or text).strip())
                  for lang, (code, text) in langs.items()} for name, langs in DEFAULT_LINES.items()}
    for lang, entry, pack in _pack_languages():      # a pack's failure lines
        for name, text in getattr(pack, "LINES", {}).items():
            out.setdefault(name, {})[lang] = (entry.tts_code, (os.getenv(f"LINE_{name.upper()}_{lang.upper()}") or text).strip())
    return out


def _voice_key(code: str, text: str, rate: int) -> str:
    from tts_live import tts_service, tts_speaker
    from voice.languages import speaker_for_tts_code      # a language with its own voice; hi / en / bn: the global one
    parts = [text, code, speaker_for_tts_code(code) or tts_speaker(), tts_service.tts_model(), str(tts_service.tts_pace()), str(rate)]
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:12]


def path_for(lang: str, code: str, text: str, rate: int) -> Path:
    return CACHE / f"ack-{lang}-{_voice_key(code, text, rate)}.pcm"


def line_path(name: str, lang: str, code: str, text: str, rate: int) -> Path:
    return CACHE / f"line-{name}-{lang}-{_voice_key(code, text, rate)}.pcm"


def _items(rate: int):
    """Every file this voice needs: (key, path, code, text, max seconds)."""
    for lang, (code, text) in texts().items():
        yield f"ack-{lang}", path_for(lang, code, text, rate), code, text, MAX_ACK_S
    for name, langs in line_texts().items():
        for lang, (code, text) in langs.items():
            yield f"line-{name}-{lang}", line_path(name, lang, code, text, rate), code, text, MAX_LINE_S


def trim(pcm: bytes, rate: int) -> bytes:
    import array
    a = array.array("h")
    a.frombytes(pcm[:len(pcm) - len(pcm) % 2])
    loud = [i for i, v in enumerate(a) if abs(v) >= TRIM_LEVEL]
    if not loud:
        return b""
    keep = int(TRIM_KEEP_S * rate)
    start, end = max(0, loud[0] - keep), min(len(a), loud[-1] + 1 + keep)
    return a[start:end].tobytes()


def load(rate: int) -> Dict[str, bytes]:
    """{lang: 16-bit mono PCM at `rate`} for the acks that exist for the current voice. Never raises."""
    found = {}
    for lang, (code, text) in texts().items():
        try:
            p = path_for(lang, code, text, rate)
            if p.exists():
                found[lang] = p.read_bytes()
            else:
                logger.info("no ack for %s (run make_acks.py)", lang)
        except Exception as err:
            logger.warning("ack for %s not loaded (%s)", lang, type(err).__name__)
    return found


def load_lines(rate: int) -> Dict[str, Dict[str, bytes]]:
    """{name: {lang: PCM}} for the failure lines that exist for the current voice. Never raises."""
    found: Dict[str, Dict[str, bytes]] = {}
    for name, langs in line_texts().items():
        for lang, (code, text) in langs.items():
            try:
                p = line_path(name, lang, code, text, rate)
                if p.exists():
                    found.setdefault(name, {})[lang] = p.read_bytes()
            except Exception as err:
                logger.warning("line %s-%s not loaded (%s)", name, lang, type(err).__name__)
    missing = sum(len(langs) for langs in line_texts().values()) - sum(len(v) for v in found.values())
    if missing:
        logger.info("%d pre-made line file(s) missing (run make_acks.py): those failures are shown, not spoken", missing)
    return found


def status(rate: Optional[int] = None) -> Dict[str, bool]:
    """{"ack-hi": True, "line-stt_failed-hi": False, ...}: whether each file exists for the current voice."""
    rate = rate or tts_live.sample_rate()
    return {key: path.exists() for key, path, _code, _text, _max in _items(rate)}


def listing(rate: Optional[int] = None) -> list:
    """[(key, text, exists)] for make_acks.py --list: no Sarvam call."""
    rate = rate or tts_live.sample_rate()
    return [(key, text, path.exists()) for key, path, _code, text, _max in _items(rate)]


def _lang_of(key: str) -> str:
    return key.rsplit("-", 1)[1]


def missing(langs, rate: Optional[int] = None) -> list:
    """The keys make() would send to Sarvam for these languages (one call each). No network."""
    rate = rate or tts_live.sample_rate()
    return [key for key, p, _c, _t, _m in _items(rate) if _lang_of(key) in langs and not p.exists()]


def make(rate: Optional[int] = None, langs=None) -> Dict[str, str]:
    """Creates the missing ack and line files (one REST TTS call per missing file; existing ones cost nothing).
    Returns {key: "made 0.62 s" / "exists 0.62 s" / "error ..."}."""
    rate = rate or tts_live.sample_rate()
    CACHE.mkdir(exist_ok=True)
    report = {}
    for key, p, code, text, max_s in _items(rate):
        if langs is not None and _lang_of(key) not in langs:
            continue
        if p.exists():
            report[key] = f"exists {len(p.read_bytes()) / 2 / rate:.2f} s"
            continue
        speech = tts_live.synthesize(text, code)
        if speech.error or not speech.pcm:
            report[key] = f"error {speech.error}"
            continue
        if speech.sample_rate != rate:
            report[key] = f"error sample rate {speech.sample_rate} != track {rate} (set SARVAM_TTS_SAMPLE_RATE={rate})"
            continue
        pcm = trim(speech.pcm, rate)
        seconds = len(pcm) / 2 / rate
        if not pcm or seconds > max_s:
            report[key] = f"error {seconds:.2f} s of audio (empty or over {max_s} s): pick a shorter text"
            continue
        p.write_bytes(pcm)
        report[key] = f"made {seconds:.2f} s"
    return report
