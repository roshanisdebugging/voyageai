"""
Completeness of the language packs (voice/lang_packs/<code>.py): a language with a pack must have EVERY string, word
list and helper that Bengali has. The list of what is needed is read from the code itself, so a new reply added to a
voice module is a missing string in every pack until the pack has it:

  tables   every module-level {"hi": ..., "en": ..., "bn": ...} dict, and every dict of such dicts   -> pack TABLES
  words    every module-level word set holding Bangla words, and every {word: n} dict with Bangla keys -> pack WORDS
  strings  every lt("key", lang, {...}, field=...) call: key and the fields it passes                -> pack STRINGS
  data     every data("key", lang, {...}) call                                                        -> pack DATA
  funcs    every fn("key", lang) hook                                                                 -> pack FUNCS

A pack's text may only use the fields its call site passes, and must format without an error.

Also proves the test itself: a complete fake pack (built from the requirements) passes, and the same pack with a table,
a word list, a string, a data entry or a helper removed, or with a wrong field, FAILS. No network, nothing written.

  python -m tests.test_voice_lang_complete
  python -m tests.test_voice_lang_complete --skeleton ta     print an empty pack for a new language (every key it needs)
"""
import ast
import importlib
import re
import sys
import types
from pathlib import Path

import tests.voice_route_harness as H  # noqa: F401  first: patches dotenv, the DB, Redis and the model

BACKEND = Path(__file__).resolve().parents[1]
LANGS = {"hi", "en", "bn"}
MODULES = ["voice.agent", "voice.draft", "voice.booking_voice", "voice.pages", "voice.pipeline", "voice.tools.lookups",
           "voice.tools.actions", "voice.tools.smart", "voice.languages", "voice.lang", "voice.confirm_words",
           "voice.bn_words", "voice.text_utils", "booking_flow", "booking_mail", "tour_guide_service", "guide_places",
           "trip_purpose", "voice.nearby_choice", "voice.tools.save_day"]
SKIP = {"LANGUAGES", "_ALL_LANGUAGES"}      # the language table itself
# Collections with Bangla in them that a pack does NOT fill, and why (everything else with Bangla in it is required).
IGNORE_WORDS = {
    "voice.bn_words:BN_NUMBERS": "an index list (0..100): a language gives its numbers as {word: n} (BN_NUMBER_VARIANTS)",
    "voice.bn_words:BN_MONTHS": "an index list: a language gives its months as {word: n} (BN_MONTH_VARIANTS) and lookups.month_name",
    "voice.draft:BN_MONTHS": "the same list, imported", "voice.tools.lookups:BN_MONTHS": "the same list, imported",
    "voice.confirm_words:POSITIVE_BN": "merged into _POSITIVE at import (the pack fills _POSITIVE)",
    "voice.confirm_words:POSITIVE_PHRASES_BN": "merged into _POSITIVE_PHRASES at import (the pack fills that)",
    "voice.confirm_words:NEGATIVE_BN": "merged into _NEGATIVE at import (the pack fills _NEGATIVE)",
    "voice.confirm_words:FILLER_BN": "merged into _FILLER at import (the pack fills _FILLER)",
    **{f"voice.tools.save_day:{n}": "reads a bare time / place answer in hi / en / bn; any other answer goes to the model"
       for n in ("_TIME_MARKERS", "_PM_WORDS", "_AM_WORDS", "_ANSWER_FILLER", "_NOT_A_PLACE")},
    "voice.booking_voice:BN_AIRLINES": "merged into _AIRLINE_PHRASES / _SAID_PHRASES at import (the pack fills those)",
}
failed = 0


def check(name, ok, detail=""):
    global failed
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {detail}"))
    failed += 0 if ok else 1


def has_bangla(s) -> bool:
    return isinstance(s, str) and any("ঀ" <= ch <= "৿" for ch in s)


def has_bangla_deep(o) -> bool:
    if isinstance(o, str):
        return has_bangla(o)
    if isinstance(o, dict):
        return any(has_bangla_deep(k) or has_bangla_deep(v) for k, v in o.items())
    if isinstance(o, (list, tuple, set, frozenset)):
        return any(has_bangla_deep(x) for x in o)
    return False


def requirements() -> dict:
    """What a pack must hold, read from the voice modules and their lt() / data() / fn() call sites."""
    tables, words = [], []
    for m in MODULES:
        mod = importlib.import_module(m)
        for n, v in sorted(vars(mod).items()):
            if n.startswith("__") or n in SKIP:
                continue
            ref = f"{m}:{n}"
            if isinstance(v, dict) and v and "bn" in v and set(v) <= LANGS | {"bn"}:
                tables.append(ref)
            elif isinstance(v, dict) and v and all(isinstance(x, dict) and "bn" in x and set(x) <= LANGS for x in v.values()):
                tables.append(ref)
            elif isinstance(v, (set, frozenset, list, tuple, dict)) and v and has_bangla_deep(v) and ref not in IGNORE_WORDS:
                words.append(ref)
    strings, data, funcs = {}, set(), set()
    for path in list(BACKEND.joinpath("voice").rglob("*.py")) + [BACKEND / "booking_flow.py"]:
        if "lang_packs" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.args \
                    and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                key = node.args[0].value
                if node.func.id == "lt":
                    strings[key] = {k.arg for k in node.keywords}
                elif node.func.id == "data":
                    data.add(key)
                elif node.func.id == "fn":
                    funcs.add(key)
    return {"tables": sorted(set(tables)), "words": sorted(set(words)), "strings": strings, "data": sorted(data),
            "funcs": sorted(funcs)}


def problems(pack, req) -> list:
    """Everything the pack misses or gets wrong."""
    out = []
    tables, wordz = getattr(pack, "TABLES", {}), getattr(pack, "WORDS", {})
    for ref in req["tables"]:
        if ref not in tables or (not tables[ref] and base_text(ref)):
            out.append(f"missing table {ref}")
    for ref in req["words"]:
        given = wordz.get(ref)
        if not given:
            out.append(f"missing word list {ref}")
            continue
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2])
        if isinstance(target, dict) and target and all(isinstance(v, (set, list, tuple, frozenset)) for v in target.values())                 and len(target) <= 10:
            for key in target:      # a dict of word collections ({"morning": ...}): every key needs words
                if not (isinstance(given, dict) and given.get(key)):
                    out.append(f"word list {ref} misses key {key!r}")
    strings = getattr(pack, "STRINGS", {})
    for key, fields in req["strings"].items():
        text = strings.get(key)
        if not isinstance(text, str) or not text.strip():
            out.append(f"missing string {key}")
            continue
        try:
            used = {f for _, f, _, _ in __import__("string").Formatter().parse(text) if f}
        except ValueError:      # a stray "{" or "}"
            out.append(f"string {key} does not format: ValueError")
            continue
        if used - fields:
            out.append(f"string {key} uses {sorted(used - fields)}, the call passes {sorted(fields)}")
        else:
            try:
                specs = {f: sp for _, f, sp, _ in __import__("string").Formatter().parse(text) if f}
                text.format(**{f: (1234 if specs.get(f) else "x") for f in fields})
            except Exception as err:     # a stray "{" or "}"
                out.append(f"string {key} does not format: {type(err).__name__}")
    for key in req["data"]:
        if not getattr(pack, "DATA", {}).get(key):
            out.append(f"missing data {key}")
    for key in req["funcs"]:
        if not callable(getattr(pack, "FUNCS", {}).get(key)):
            out.append(f"missing helper {key}")
    for ref, value in tables.items():       # a table text uses the same {fields} as the English one
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2], None)
        if isinstance(target, dict):
            pairs = ([(ref, value, base(target))] if any(k in LANGS for k in target) else
                     [(f"{ref}[{k}]", value.get(k) if isinstance(value, dict) else None, base(v)) for k, v in target.items()])
            for label, got, want in pairs:
                if isinstance(want, str) and isinstance(got, str):
                    try:
                        a = {f for _, f, _, _ in __import__("string").Formatter().parse(got) if f}
                        b = {f for _, f, _, _ in __import__("string").Formatter().parse(want) if f}
                    except ValueError:
                        out.append(f"table {label} has a stray brace")
                        continue
                    if a != b:
                        out.append(f"table {label} uses {sorted(a)}, English uses {sorted(b)}")
    for ref, value in tables.items():       # a table text must exist, and a dict-of-dicts needs every field
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2], None)
        if isinstance(target, dict) and not any(k in LANGS for k in target) and isinstance(value, dict):
            for field in target:
                if not value.get(field):
                    out.append(f"table {ref} misses field {field!r}")
    return out


def base(table: dict):
    """The English text of a language table (Hindi or Bengali when it has none)."""
    return table.get("en", table.get("hi", table.get("bn")))


def marked(value, code):
    if isinstance(value, str):
        return f"[{code}] {value}"
    return value


def base_text(ref):
    """The English text of a table ('' when the English one is deliberately empty, e.g. PURPOSE_SKIPPED)."""
    target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2], None)
    return not (isinstance(target, dict) and target.get("en") == "")


def fake_words(target, code):
    """Words in the shape the target takes: a set / list of words, {word: value}, {key: words}, a list of phrases."""
    word = f"{code}word"
    if isinstance(target, dict):
        if target and all(isinstance(v, (set, list, tuple, frozenset)) for v in target.values()):
            return {k: [word] for k in target}
        return {word: next(iter(target.values()))}
    first = next(iter(target))
    if isinstance(first, tuple) and len(first) == 2 and isinstance(first[0], tuple):
        return [((word,), first[1])]          # (phrase words, name)
    if isinstance(first, tuple):
        return [(word,)]                       # a phrase
    return [word]


def fake_pack(req, code="zz") -> types.ModuleType:
    """A complete pack made from the requirements (every text is the English one with a marker)."""
    mod = types.ModuleType(f"voice.lang_packs.{code}")
    mod.CODE = code
    mod.TABLES, mod.WORDS, mod.STRINGS, mod.DATA, mod.FUNCS = {}, {}, {}, {}, {}
    for ref in req["tables"]:
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2])
        if any(k in LANGS for k in target):
            mod.TABLES[ref] = marked(base(target), code)
        else:
            mod.TABLES[ref] = {f: marked(base(v), code) for f, v in target.items()}
    for ref in req["words"]:
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2])
        mod.WORDS[ref] = fake_words(target, code)
    for key, fields in req["strings"].items():
        mod.STRINGS[key] = f"[{code}] " + " ".join("{" + f + "}" for f in sorted(fields))
    for key in req["data"]:
        mod.DATA[key] = {0: "x"}
    for key in req["funcs"]:
        mod.FUNCS[key] = lambda *a, **k: ""
    return mod


def skeleton(code: str, req) -> str:
    """The source of an empty pack for `code`: every table, word list, string, data and helper the code needs, each with
    its English text as a reminder of what to translate (a pack author replaces them)."""
    out = [f'"""Language pack: {code} (see voice/lang_packs/__init__.py). Generated skeleton: translate every value."""',
           f'CODE = "{code}"', "", "TABLES = {"]
    for ref in req["tables"]:
        target = getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2])
        value = base(target) if any(k in LANGS for k in target) else {f: base(v) for f, v in target.items()}
        out.append(f"    {ref!r}: {value!r},")
    out += ["}", "", "WORDS = {"]
    for ref in req["words"]:
        out.append(f"    {ref!r}: [],      # words in {code}" if not isinstance(
            getattr(importlib.import_module(ref.partition(":")[0]), ref.partition(":")[2]), dict) else f"    {ref!r}: {{}},")
    out += ["}", "", "STRINGS = {"]
    for key, fields in sorted(req["strings"].items()):
        out.append(f"    {key!r}: '',      # fields: {sorted(fields) or 'none'}")
    out += ["}", "", "DATA = {"] + [f"    {k!r}: {{}}," for k in req["data"]] + ["}", "", "FUNCS = {"]
    out += [f"    {k!r}: None,      # a function" for k in req["funcs"]] + ["}", ""]
    return chr(10).join(out)


# ---------------------------------------------------------------------------------------------------------------------
req = requirements()
if "--skeleton" in sys.argv:
    print(skeleton(sys.argv[sys.argv.index("--skeleton") + 1], req))
    sys.exit(0)
print(f"requirements: {len(req['tables'])} tables, {len(req['words'])} word lists, {len(req['strings'])} strings, "
      f"{len(req['data'])} data, {len(req['funcs'])} helpers")
check("the code has things to translate (the scan found them)",
      len(req["tables"]) > 50 and len(req["words"]) >= 5 and len(req["strings"]) >= 40 and req["funcs"], req)

print("\n== 1. every language that has a pack (the real ones)")
from voice import languages as L, lang_packs as LP
real = [code for code, lang in dict.items(L.LANGUAGES) if lang.pack]      # hidden (beta) ones too
print(f"   languages with a pack: {real or 'none yet'}")
for code in real:
    pack = LP.pack_module(code)
    miss = problems(pack, req)
    check(f"{code}: the pack is complete ({len(req['tables'])} tables, {len(req['words'])} word lists, "
          f"{len(req['strings'])} strings, {len(req['data'])} data, {len(req['funcs'])} helpers)", not miss, miss[:8])
    lang = dict.__getitem__(L.LANGUAGES, code)
    check(f"{code}: the table entry has a speaker, an STT pin and a script range",
          bool(lang.speaker and lang.sarvam_stt_code and lang.script), (lang.speaker, lang.sarvam_stt_code, lang.script))
check("a language without a pack is not marked as having one", all(not L.LANGUAGES[c].pack for c in ("hi", "en", "bn")))

print("\n== 2. the test itself: a complete fake pack passes, an incomplete one fails")
complete = fake_pack(req)
check("a complete fake pack has no problems", problems(complete, req) == [], problems(complete, req)[:5])


def without(mod, attr, key):
    clone = types.ModuleType(mod.__name__)
    clone.CODE = mod.CODE
    for a in ("TABLES", "WORDS", "STRINGS", "DATA", "FUNCS"):
        setattr(clone, a, dict(getattr(mod, a)))
    getattr(clone, attr).pop(key)
    return clone


for attr, group in (("TABLES", req["tables"]), ("WORDS", req["words"]), ("STRINGS", list(req["strings"])),
                    ("DATA", req["data"]), ("FUNCS", req["funcs"])):
    if group:
        miss = problems(without(complete, attr, group[0]), req)
        check(f"the fake pack without {attr} {group[0]!r} FAILS", len(miss) == 1 and group[0] in miss[0], miss)
some = next(k for k, f in req["strings"].items() if f)
bad = fake_pack(req)
bad.STRINGS[some] = "[zz] {no_such_field}"
check("a string that uses a field the call does not pass FAILS", len(problems(bad, req)) == 1, problems(bad, req))
bad = fake_pack(req)
bad.STRINGS[some] = "[zz] {"
check("a string with a stray brace FAILS", len(problems(bad, req)) == 1, problems(bad, req))
bad = fake_pack(req)
bad.STRINGS[next(iter(req["strings"]))] = "   "
check("an empty string FAILS", len(problems(bad, req)) == 1, problems(bad, req))
nested = next((r for r in req["tables"] if not any(k in LANGS for k in getattr(importlib.import_module(r.partition(":")[0]), r.partition(":")[2]))), None)
if nested:
    bad = fake_pack(req)
    field = next(iter(bad.TABLES[nested]))
    bad.TABLES[nested] = {k: v for k, v in bad.TABLES[nested].items() if k != field}
    check("a table of tables missing one field FAILS", any(field in p for p in problems(bad, req)), problems(bad, req))

print("\n== 3. installing a pack changes only its own language")
import json
sys.modules["voice.lang_packs.zz"] = complete
LP._MODULES.pop("zz", None)
from voice import agent as A
before = {k: dict(v) if isinstance(v, dict) else v for k, v in vars(A).items() if k == "UNCLEAR_REPLY"}
hi_before = dict(A.UNCLEAR_REPLY)
check("install() installs the fake pack", LP.install("zz"))
check("... adds its own key to a table", "zz" in A.UNCLEAR_REPLY and A.UNCLEAR_REPLY["zz"].startswith("[zz]"), A.UNCLEAR_REPLY)
check("... and leaves hi / en / bn exactly as they were",
      {k: v for k, v in A.UNCLEAR_REPLY.items() if k in LANGS} == {k: v for k, v in hi_before.items() if k in LANGS})
check("... idempotent: installing twice adds nothing twice", LP.install("zz") and len(A.UNCLEAR_REPLY) == len(hi_before) + 1)
check("lt(): hi / en / bn read their own literal; the pack's string is read only for its own language",
      LP.lt("k", "hi", {"hi": "A", "en": "B", "bn": "C"}) == "A" and LP.lt("k", "bn", {"hi": "A", "en": "B", "bn": "C"}) == "C"
      and LP.lt(some, "zz", {"hi": "A", "en": "B", "bn": "C"}, **{f: "v" for f in req["strings"][some]}).startswith("[zz]"))
check("lt(): a language with no string falls back to English (and never raises)",
      LP.lt("nope", "qq", {"hi": "A", "en": "B", "bn": "C"}) == "B")

print(f"\n{failed} check(s) failed" if failed else "\nAll checks passed")
sys.exit(1 if failed else 0)
