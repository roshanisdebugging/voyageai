"""
Language packs: everything a NEW voice language says or reads, in one file per language (voice/lang_packs/<code>.py).
Hindi, English and Bengali stay where they are (the template dicts and word lists in the voice modules); a pack only
ADDS its language to them. Nothing here changes a hi / en / bn word.

A pack module has these (all optional except CODE):

  CODE      "ta"
  TABLES    {"voice.agent:UNCLEAR_REPLY": "text", ...}
            for a module-level dict keyed by language ({"hi": ..., "en": ..., "bn": ...}) the pack adds CODE -> text.
            For a dict of dicts (QUESTIONS[field][lang]) the value is {field: text}.
  WORDS     {"voice.agent:_YES_CORE": ["ஆம்", ...], ...}
            for a module-level set / list of words the pack adds its own words to (set: added, list: appended,
            dict {word: value}: the pack gives a dict).
  STRINGS   {"lookups.no_place": "text with {name}", ...}
            the inline replies, one per lt(...) call site (see lt below). Fields are .format() names.
  DATA      {"lookups.day_words.1": {0: "...", 1: "...", 2: "..."}}   a non-sentence value of a data() call site
  FUNCS     {"draft.nights_words": callable, ...}
            the few language-specific helpers (plural rules, number words); see fn().

install(code) puts TABLES and WORDS into the modules (once, and only when the language is used). The completeness test
(tests/test_voice_lang_complete.py) fails when a pack misses any table, word list or string that "bn" has.
"""
from __future__ import annotations

import importlib
import logging
import threading
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger("voice")

_LOCK = threading.RLock()
_INSTALLED: set = set()
_MODULES: Dict[str, Any] = {}
HAS_PACKS = False       # becomes True when a language with a pack is installed; hi / en / bn never read a pack


def pack_module(code: Optional[str]):
    """The pack module of a language, or None (hi, en, bn and unknown codes have none)."""
    if not code:
        return None
    with _LOCK:
        if code not in _MODULES:
            try:
                _MODULES[code] = importlib.import_module(f"voice.lang_packs.{code}")
            except ImportError:
                _MODULES[code] = None
        return _MODULES[code]


def has_pack(code: Optional[str]) -> bool:
    return pack_module(code) is not None


def install(code: Optional[str]) -> bool:
    """Add a pack's tables and word lists to the voice modules. Idempotent; True when the pack is installed."""
    global HAS_PACKS
    pack = pack_module(code)
    if pack is None:
        return False
    with _LOCK:
        if code in _INSTALLED:
            return True
        for ref, value in getattr(pack, "TABLES", {}).items():
            target = _target(ref)
            if any(k in ("hi", "en", "bn") for k in target):                # {"hi": ..., "en": ..., "bn": ...}
                target[code] = value
            else:                                                            # {field: {"hi": ...}}
                for field, text in value.items():
                    target[field][code] = text
        for ref, words in getattr(pack, "WORDS", {}).items():
            target = _target(ref)
            if isinstance(target, set):
                target.update(words)
            elif isinstance(target, dict):                                   # {word: number} and the like
                target.update(words)
            elif isinstance(target, list):
                target.extend(w for w in words if w not in target)
            else:                                                            # frozenset: rebound in its module
                module, _, name = ref.partition(":")
                setattr(importlib.import_module(module), name, type(target)(set(target) | set(words)))
        _INSTALLED.add(code)
        HAS_PACKS = True
    return True


def _target(ref: str):
    module, _, name = ref.partition(":")
    return getattr(importlib.import_module(module), name)


def text(key: str, lang: Optional[str]) -> Optional[str]:
    """A pack's inline string, or None."""
    pack = pack_module(lang)
    return getattr(pack, "STRINGS", {}).get(key) if pack is not None else None


def lt(key: str, lang: Optional[str], texts: Dict[str, str], **fields: Any) -> str:
    """The reply for a language. `texts` is the {"hi": ..., "en": ..., "bn": ...} literal exactly as it was written at
    the call site: hi / en / bn read it as before (the same expression, the same bytes). Any other language reads its
    pack's STRINGS[key].format(**fields) (the same values the f-strings used)."""
    if lang in texts:
        return texts[lang]
    found = text(key, lang)
    if found is None:
        logger.warning("[LANG] missing string key=%s lang=%s", key, lang)
        return texts["en"]
    return found.format(**fields)


def fn(key: str, lang: Optional[str]) -> Optional[Callable]:
    """A pack's helper for a language-specific function, or None (then the function's own code runs, as before)."""
    pack = pack_module(lang)
    return getattr(pack, "FUNCS", {}).get(key) if pack is not None else None


def data(key: str, lang: Optional[str], texts: Dict[str, Any]) -> Any:
    """Like lt(), for a value that is not a sentence (a {number: word} table): hi / en / bn read `texts` as written,
    any other language reads its pack's DATA[key]."""
    if lang in texts:
        return texts[lang]
    pack = pack_module(lang)
    found = getattr(pack, "DATA", {}).get(key) if pack is not None else None
    if found is None:
        logger.warning("[LANG] missing data key=%s lang=%s", key, lang)
        return texts["en"]
    return found
