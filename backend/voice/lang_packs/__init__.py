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
            for a module-level word collection the pack adds its own words to: set / list: added; dict {word: value}:
            updated; dict of word sets ({"morning": [...]}): merged key by key; a list of phrases: tuples are appended;
            tuple / frozenset: rebound in its module.
  STRINGS   {"lookups.no_place": "text with {name}", ...}
            the inline replies, one per lt(...) call site (see lt below). Fields are .format() names.
  DATA      {"lookups.day_words.1": {0: "...", 1: "...", 2: "..."}}   a non-sentence value of a data() call site
  AFTER     a function run once after the words are in (to rebuild a set computed from others at import)
  RESET     ("voice.bn_words:_NUM", ...)   module caches set back to None after the words are added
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
            _add_words(ref, words)
        for ref in getattr(pack, "RESET", ()):          # lazily built caches that must be rebuilt with the new words
            module, _, name = ref.partition(":")
            setattr(importlib.import_module(module), name, None)
        after = getattr(pack, "AFTER", None)
        if callable(after):
            after()
        _INSTALLED.add(code)
        HAS_PACKS = True
    return True


def _add_words(ref: str, words: Any) -> None:
    """Add a pack's words to the module-level collection `ref` ("module:NAME"), in place when the type allows it:
    set / list / dict are extended; a tuple or frozenset (immutable) is rebound in its module (no module imports these
    by name: tests/test_voice_lang_tamil.py checks that). A dict of word collections (_TIMES, _SERVICE_WORDS ...) is
    merged key by key; a dict of word -> value (numbers, months) is updated."""
    target = _target(ref)
    if isinstance(target, dict):
        if target and all(isinstance(v, (set, list, tuple, frozenset)) for v in target.values()):
            for key, extra in words.items():
                have = target.get(key)
                if isinstance(have, set):
                    have.update(extra)
                elif isinstance(have, list):
                    have.extend(w for w in extra if w not in have)
                elif have is None:
                    target[key] = type(next(iter(target.values())))(extra)
                else:
                    target[key] = type(have)(tuple(have) + tuple(w for w in extra if w not in have))
        else:
            target.update(words)
    elif isinstance(target, set):
        target.update(words)
    elif isinstance(target, list):
        target.extend(w for w in words if w not in target)
    else:                                                    # tuple / frozenset: rebound in its module
        module, _, name = ref.partition(":")
        merged = tuple(target) + tuple(w for w in words if w not in target)
        setattr(importlib.import_module(module), name, type(target)(merged) if isinstance(target, tuple) else frozenset(merged))


def _target(ref: str):
    module, _, name = ref.partition(":")
    return getattr(importlib.import_module(module), name)


def alias(code: Optional[str], said: str) -> str:
    """A pack's ALIASES: words that are a short answer in that language but an ordinary word in Hindi (Marathi "हो" =
    yes), so they can't go into the shared word lists. Applied to that language's turns only, and only when EVERY word
    of a short utterance is such a word or one of the pack's yes / no words; otherwise the text is unchanged."""
    pack = pack_module(code)
    aliases = getattr(pack, "ALIASES", None) if pack is not None else None
    if not aliases:
        return said
    from voice.text_utils import words
    said_words = words(said)
    known = set(pack.WORDS["voice.agent:_YES"]) | set(pack.WORDS["voice.agent:_NO"]) | set(aliases)
    if not said_words or len(said_words) > 4 or not all(w in known for w in said_words):
        return said
    if not any(w in aliases for w in said_words):
        return said
    return " ".join(aliases.get(w, w) for w in said_words)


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
