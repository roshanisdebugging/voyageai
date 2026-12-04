"""Cached acknowledgements ("Ek second."): played only when the brain has not answered ACK_AFTER_S after a turn
starts (see agent.BrainTurns / Speaker.ack). The audio is made ONCE with Sarvam by make_acks.py and kept in
ack_cache/ (gitignored); a session only reads the files, so a turn never costs a TTS call.

Each file name carries a hash of everything that changes the sound (text, language, speaker, model, pace, sample
rate): change the voice and the old files simply don't match any more; the agent then logs "no ack for <lang>" and
plays none until make_acks.py is run again. Leading / trailing silence is trimmed so the ack is as short as possible.

The Hindi text is gender-neutral on purpose ("Dekhta hoon" / "Dekhti hoon" depend on the voice). Override any text
with ACK_TEXT_HI / ACK_TEXT_EN / ACK_TEXT_BN (then run make_acks.py again).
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


def texts() -> Dict[str, Tuple[str, str]]:
    out = {}
    for lang, (code, text) in DEFAULT_TEXTS.items():
        out[lang] = (code, (os.getenv(f"ACK_TEXT_{lang.upper()}") or text).strip())
    return out


def _voice_key(code: str, text: str, rate: int) -> str:
    from tts_live import tts_service, tts_speaker
    parts = [text, code, tts_speaker(), tts_service.tts_model(), str(tts_service.tts_pace()), str(rate)]
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:12]


def path_for(lang: str, code: str, text: str, rate: int) -> Path:
    return CACHE / f"ack-{lang}-{_voice_key(code, text, rate)}.pcm"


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


def status(rate: Optional[int] = None) -> Dict[str, bool]:
    """{"ack-hi": True, ...}: whether each file exists for the current voice (scripts/check_voice_setup.py)."""
    rate = rate or tts_live.sample_rate()
    return {f"ack-{lang}": path_for(lang, code, text, rate).exists() for lang, (code, text) in texts().items()}


def make(rate: Optional[int] = None) -> Dict[str, str]:
    """Creates the missing ack files (one REST TTS call per missing language; existing ones cost nothing).
    Returns {lang: "made 0.62 s" / "exists 0.62 s" / "error ..."}."""
    rate = rate or tts_live.sample_rate()
    CACHE.mkdir(exist_ok=True)
    report = {}
    for lang, (code, text) in texts().items():
        p = path_for(lang, code, text, rate)
        if p.exists():
            report[lang] = f"exists {len(p.read_bytes()) / 2 / rate:.2f} s"
            continue
        speech = tts_live.synthesize(text, code)
        if speech.error or not speech.pcm:
            report[lang] = f"error {speech.error}"
            continue
        if speech.sample_rate != rate:
            report[lang] = f"error sample rate {speech.sample_rate} != track {rate} (set SARVAM_TTS_SAMPLE_RATE={rate})"
            continue
        pcm = trim(speech.pcm, rate)
        seconds = len(pcm) / 2 / rate
        if not pcm or seconds > MAX_ACK_S:
            report[lang] = f"error {seconds:.2f} s of audio (empty or over {MAX_ACK_S} s): pick a shorter text"
            continue
        p.write_bytes(pcm)
        report[lang] = f"made {seconds:.2f} s"
    return report
