"""
The voice languages the user can choose (feat/language). ONE table: adding a language is one entry here.

The user's choice ("voice language") comes with every voice turn ("start" message, field "language") and with the
Confirm / Cancel taps. It is one of:
  "auto"  the default: exactly the behaviour from before. STT detects the language, voice/lang.detect_lang picks
          the Hinglish ("hi") or English ("en") templates from the user's words, the model replies in the language
          the user spoke, and the TTS voice follows the reply's own words.
  a code  from LANGUAGES with selectable=True: STT is pinned to stt_code, every code-written reply uses that
          language's templates, the model is told "Always reply in <prompt_name>, whatever language the user
          speaks", and TTS uses tts_code.
Anything else (unknown, empty, not a string, not selectable) means "auto".

Templates exist for "hi" (Hinglish in Roman script, as the existing templates are), "en" and "bn" (Bengali in Bangla
script, beta: written by us, not yet checked by a native speaker; docs/bengali_review.md). A language with
has_templates=False gets the English templates (template_lang) and one log line per conversation:
"[LANG] templates=fallback_en lang=<code>". Its STT, TTS and model reply language still follow the table.

A new language is one entry here (has_templates=False until its templates are written), e.g. Tamil:
    "ta": Language("ta", "Tamil", "தமிழ்", stt_code="ta", tts_code="ta-IN", prompt_name="Tamil (Tamil script)",
                   has_templates=False),
"""
from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from typing import Any, Dict, Optional

AUTO = "auto"


@dataclass(frozen=True)
class Language:
    code: str              # our code; also the key of the templates when has_templates
    name: str              # display name in English
    native_name: str       # display name in the language itself (the app's selector shows it)
    stt_code: str          # pinned speech-to-text language (OpenAI transcribe `languages[]`)
    tts_code: str          # Sarvam target_language_code
    prompt_name: str       # the language as the model prompt names it
    has_templates: bool    # fixed code-written replies exist in this language
    selectable: bool = True
    # --- added by the language framework: all default to "as before", so hi / en / bn are unchanged ---------------
    pack: bool = False                       # strings and words live in voice/lang_packs/<code>.py (installed on use)
    beta: bool = False                       # offered in the app's selector as "beta"; an unclear yes / no asks again
    livekit_only: bool = False               # not offered on the old push-to-talk engine (/ws/voice)
    sarvam_stt_code: Optional[str] = None    # LiveKit's Sarvam STT is pinned to this code (codemix mode, native script);
    #                                          None = today's request (language_code=unknown, Roman script)
    speaker: Optional[str] = None            # Sarvam voice for this language; None = the global VOICE_TTS_SPEAKER
    script: Optional[tuple] = None           # (first, last) code point of its script: letters a booking name may hold


_ALL_LANGUAGES: Dict[str, Language] = {
    "hi": Language("hi", "Hindi", "हिन्दी", stt_code="hi", tts_code="hi-IN",
                   prompt_name="Hindi (Hinglish in Roman script is fine)", has_templates=True),
    "en": Language("en", "English", "English", stt_code="en", tts_code="en-IN", prompt_name="English",
                   has_templates=True),
    # beta: templates in voice/*.py and booking_flow.py ("bn" keys), listening words in confirm_words.py,
    # booking_voice.py, draft.py, trip_purpose.py and voice/text_utils.py
    "bn": Language("bn", "Bengali (beta)", "বাংলা", stt_code="bn", tts_code="bn-IN",
                   prompt_name="Bengali (Bangla script)", has_templates=True),
    # A language added by a pack (voice/lang_packs/ta.py). A beta language (see beta_enabled).
    # Colloquial spoken Tamil in Tamil script; STT pinned to ta-IN (codemix), its own male voice.
    "ta": Language("ta", "Tamil (beta)", "தமிழ்", stt_code="ta", tts_code="ta-IN",
                   prompt_name="Tamil (colloquial spoken Tamil, Tamil script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="ta-IN", speaker="vijay_ta_narration",
                   script=(0x0B80, 0x0BFF)),
    "ml": Language("ml", "Malayalam (beta)", "മലയാളം", stt_code="ml", tts_code="ml-IN",
                   prompt_name="Malayalam (colloquial spoken Malayalam, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="ml-IN", speaker="aayan_hi_conversational",
                   script=(0x0D00, 0x0D7F)),
    "te": Language("te", "Telugu (beta)", "తెలుగు", stt_code="te", tts_code="te-IN",
                   prompt_name="Telugu (colloquial spoken Telugu, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="te-IN", speaker="tarun_te_narration",
                   script=(0x0C00, 0x0C7F)),
    "kn": Language("kn", "Kannada (beta)", "ಕನ್ನಡ", stt_code="kn", tts_code="kn-IN",
                   prompt_name="Kannada (colloquial spoken Kannada, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="kn-IN", speaker="chetan_kn_conversation",
                   script=(0x0C80, 0x0CFF)),
    "mr": Language("mr", "Marathi (beta)", "मराठी", stt_code="mr", tts_code="mr-IN",
                   prompt_name="Marathi (colloquial spoken Marathi, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="mr-IN", speaker="nilesh_mr_conversation",
                   script=(0x0900, 0x097F)),
    "gu": Language("gu", "Gujarati (beta)", "ગુજરાતી", stt_code="gu", tts_code="gu-IN",
                   prompt_name="Gujarati (colloquial spoken Gujarati, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="gu-IN", speaker="bhavik_gu_conversation",
                   script=(0x0A80, 0x0AFF)),
    "pa": Language("pa", "Punjabi (beta)", "ਪੰਜਾਬੀ", stt_code="pa", tts_code="pa-IN",
                   prompt_name="Punjabi (colloquial spoken Punjabi, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="pa-IN", speaker="anand_pa_conversation",
                   script=(0x0A00, 0x0A7F)),
    "od": Language("od", "Odia (beta)", "ଓଡ଼ିଆ", stt_code="or", tts_code="od-IN",
                   prompt_name="Odia (colloquial spoken Odia, in its own script)", has_templates=True, pack=True,
                   beta=True, livekit_only=True, sarvam_stt_code="od-IN", speaker="aayan_hi_conversational",
                   script=(0x0B00, 0x0B7F)),
}

# Beta languages (a pack, beta=True) are ON by default (DEFAULT_BETA_LANGUAGES). VOICE_BETA_LANGUAGES in the server's .env
# (comma separated codes) replaces that list; set to an EMPTY value it turns them all off (kill switch). Off = the language
# is unknown: "auto" for a choice, "hi" for tkey, as if it were not in the table.
# The frontend keeps the same list (frontend/src/voice/voiceLanguage.ts).
BETA_ENV = "VOICE_BETA_LANGUAGES"
DEFAULT_BETA_LANGUAGES = "ta,ml,te,kn,mr,gu,pa,od"


def beta_enabled(code: str) -> bool:
    raw = os.getenv(BETA_ENV)
    if raw is None:             # unset: the default list. Set but empty: none.
        raw = DEFAULT_BETA_LANGUAGES
    return code in {c.strip().lower() for c in raw.split(",") if c.strip()}


def _on(lang: Optional["Language"]) -> bool:
    return lang is not None and (not lang.beta or beta_enabled(lang.code))


class _VisibleLanguages(dict):
    """LANGUAGES: hi / en / bn always, plus a beta language only while it is on (beta_enabled). A language that is
    off is not in the table at all (not in get / in / iteration), so no caller needs to know about the switch. Reads the
    environment on every access (nothing is cached), so a server that sets the variable needs no restart logic."""

    def _view(self) -> Dict[str, Language]:
        return {code: lang for code, lang in dict.items(self) if _on(lang)}

    def __getitem__(self, code):
        return self._view()[code]

    def get(self, code, default=None):
        return self._view().get(code, default)

    def __contains__(self, code):
        return code in self._view()

    def __iter__(self):
        return iter(self._view())

    def __len__(self):
        return len(self._view())

    def keys(self):
        return self._view().keys()

    def values(self):
        return self._view().values()

    def items(self):
        return self._view().items()

    def __setitem__(self, code, lang):      # tests register a made-up language
        dict.__setitem__(self, code, lang)

    def __repr__(self):
        return repr(self._view())


LANGUAGES: Dict[str, Language] = _VisibleLanguages(_ALL_LANGUAGES)     # the dict itself holds every language; reads are filtered

_FALLBACK_LOGGED: set = set()      # (conversation_id, code): "templates=fallback_en" logged once per conversation
_FALLBACK_LOCK = threading.Lock()
_FALLBACK_MAX = 5000


# The joining words of spoken lists ("Charminar ya Golconda?"), per template language.
OR_WORD = {"hi": " ya ", "en": " or ", "bn": " নাকি "}
AND_WORD = {"hi": " aur ", "en": " and ", "bn": " আর "}


def tkey(lang: Optional[str]) -> str:
    """The template key for a reply language: a language with templates as is; anything else "hi" (what the code
    did before Bengali: every non-English language read the Hinglish templates)."""
    found = LANGUAGES.get(lang or "")
    return lang if found is not None and found.has_templates and _on(found) else "hi"


def screen_lang(lang: Optional[str]) -> str:
    """The language of on-screen labels (booking buttons, card labels, status lines): "hi" and "en" as before; Bengali
    and any other voice language -> English (the app's written screens are English)."""
    return lang if lang in ("hi", "en") else ("hi" if not lang else "en")


def normalize_choice(value: Any) -> str:
    """The user's choice -> "auto" or a selectable code from LANGUAGES. Unknown / missing / bad type -> "auto"."""
    if not isinstance(value, str):
        return AUTO
    code = value.strip().lower()[:10]
    lang = LANGUAGES.get(code)
    return code if lang is not None and lang.selectable and _on(lang) else AUTO


def chosen(choice: Optional[str]) -> Optional[Language]:
    """The chosen Language, or None for auto. A language with a pack gets its strings and words installed here, the
    first time it is chosen (hi / en / bn have no pack: nothing happens for them)."""
    lang = LANGUAGES.get(normalize_choice(choice))
    if lang is not None and lang.pack:
        from voice import lang_packs
        lang_packs.install(lang.code)
    return lang


def template_lang(choice: Optional[str], conversation_id: Optional[str] = None) -> Optional[str]:
    """The template key ("hi" / "en") for a chosen language, or None for auto (the caller detects it as before).
    A language without templates -> "en", logged once per conversation."""
    lang = chosen(choice)
    if lang is None:
        return None
    if lang.has_templates:
        return lang.code
    key = (conversation_id or "-", lang.code)
    with _FALLBACK_LOCK:
        first = key not in _FALLBACK_LOGGED
        if first:
            if len(_FALLBACK_LOGGED) >= _FALLBACK_MAX:
                _FALLBACK_LOGGED.clear()
            _FALLBACK_LOGGED.add(key)
    if first:
        print(f"[LANG] templates=fallback_en lang={lang.code}", flush=True)
    return "en"


def entry(choice: Optional[str]) -> Optional[Language]:
    """The chosen Language as a plain table read, without installing its pack: for code that only needs a setting. The
    LiveKit agent runs in its own venv, where a pack cannot be installed (no database packages there)."""
    return LANGUAGES.get(normalize_choice(choice))


def stt_languages(choice: Optional[str]) -> Optional[list]:
    """The STT pin for a chosen language ([stt_code]), or None for auto (VOICE_STT_LANGUAGES / auto-detect)."""
    lang = chosen(choice)
    return [lang.stt_code] if lang is not None else None


def tts_code(choice: Optional[str]) -> Optional[str]:
    """Sarvam's language code for a chosen language, or None for auto (the reply's own words decide)."""
    lang = chosen(choice)
    return lang.tts_code if lang is not None else None


def sarvam_stt_code(choice: Optional[str]) -> Optional[str]:
    """LiveKit's Sarvam STT pin for a chosen language ("ta-IN"), or None: auto, hi, en and bn keep today's request
    (language_code=unknown, Roman script). Only languages with sarvam_stt_code set are pinned."""
    lang = entry(choice)
    return lang.sarvam_stt_code if lang is not None else None


def speaker(choice: Optional[str]) -> Optional[str]:
    """The Sarvam voice of a chosen language, or None (the global VOICE_TTS_SPEAKER, as before)."""
    lang = entry(choice)
    return lang.speaker if lang is not None else None


def speaker_for_tts_code(code: Optional[str]) -> Optional[str]:
    """The own voice of the language spoken with this Sarvam code ("ta-IN"), or None: hi / en / bn and any language
    without its own speaker use the global VOICE_TTS_SPEAKER, exactly as before."""
    for lang in LANGUAGES.values():
        if lang.speaker and lang.tts_code == code and _on(lang):
            return lang.speaker
    return None


def script_range(lang: Optional[str]) -> Optional[tuple]:
    """The code-point range of a language's script for booking names (Tamil: 0x0B80-0x0BFF), or None: hi / en / bn
    and every language without one (the existing rules apply)."""
    found = LANGUAGES.get(lang or "")
    return found.script if found is not None and _on(found) else None


def is_beta(choice: Optional[str]) -> bool:
    lang = chosen(choice)
    return bool(lang is not None and lang.beta)


def reply_rule(choice: Optional[str]) -> Optional[str]:
    """The model prompt line for a chosen language, or None for auto (the prompt stays as it was)."""
    lang = chosen(choice)
    if lang is None:
        return None
    if lang.code in _RULE_OVERRIDE:
        return _RULE_OVERRIDE[lang.code]
    return f"- Always reply in {lang.prompt_name}, whatever language the user speaks."


# A language whose model line needs more than its name (the script to write in).
_RULE_OVERRIDE = {"bn": "- Always reply in Bengali, whatever language the user speaks; use Bangla script."}
