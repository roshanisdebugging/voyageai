"""
Golden dump of EVERY hi / en / bn template dict in the backend source (module-level tables AND the inline literals inside
functions), written before the language-framework refactor. After the refactor the same scan must give the same
strings, byte for byte: the refactor moves inline literals into tables, it never changes a word.

How it compares: the source files are parsed (ast), every dict whose keys are all "hi" / "en" / "bn" (2 or more) is
found, and its values are written in one normal form: plain text stays as is, an f-string or a "{name}" template keeps
its text with every replacement field reduced to "{}" (plus its format spec), so a renamed field is not a change but a
changed word is. A `{...}.get(lang, "Default")` counts "Default" as the en value. The dumps are compared as a sorted
list of entries (where a dict lives is not part of the comparison, because inline literals become tables).

  python -m tests.test_voice_lang_golden            compare the source with tests/fixtures/voice_lang_golden.json
  python -m tests.test_voice_lang_golden --write    regenerate the fixture (only on purpose; the first run is the golden)
  python -m tests.test_voice_lang_golden --stats    print the counts only
  python -m tests.test_voice_lang_golden --strict   also fail when an inline literal is not wrapped by lt() / data()

No network, no Redis, no database.
"""
import ast
import json
import string
import sys
from collections import Counter
from pathlib import Path

import os
BACKEND = Path(os.environ.get("GOLDEN_SOURCE") or Path(__file__).resolve().parents[1])
TESTS = Path(__file__).resolve().parents[1]
FIXTURE = TESTS / "tests" / "fixtures" / "voice_lang_golden.json"
LANGS = {"hi", "en", "bn"}
SKIP_PARTS = ("tests", "scripts", "venv", ".venv", "lang_packs", "__pycache__", "test_audio_folder", "logs")


def source_files():
    for p in sorted(BACKEND.rglob("*.py")):
        rel = p.relative_to(BACKEND).parts
        if any(part in SKIP_PARTS for part in rel[:-1]) or p.name.startswith("test_"):
            continue
        yield p


def template(text: str) -> str:
    """"{name!r:>5} and {{x}}" -> "{!r:>5} and {{x}}": the field names go, everything else stays."""
    out = []
    for lit, field, spec, conv in string.Formatter().parse(text):
        out.append(lit)
        if field is not None:
            out.append("{" + (f"!{conv}" if conv else "") + (f":{spec}" if spec else "") + "}")
    return "".join(out)


def fstring(node: ast.JoinedStr) -> str:
    out = []
    for part in node.values:
        if isinstance(part, ast.Constant):
            out.append(str(part.value).replace("{", "{{").replace("}", "}}"))
        else:       # FormattedValue
            spec = ""
            if part.format_spec is not None:
                spec = "".join(str(v.value) if isinstance(v, ast.Constant) else "{}" for v in part.format_spec.values)
            conv = {115: "s", 114: "r", 97: "a"}.get(part.conversion, "")
            out.append("{" + (f"!{conv}" if conv else "") + (f":{spec}" if spec else "") + "}")
    return "".join(out)


def value(node):
    if isinstance(node, ast.Constant):
        return template(node.value) if isinstance(node.value, str) else node.value
    if isinstance(node, ast.JoinedStr):
        return fstring(node)
    if isinstance(node, ast.Dict):
        return {str(value(k)) if k is not None else "**": value(v) for k, v in zip(node.keys, node.values)}
    if isinstance(node, (ast.List, ast.Tuple)):
        return [value(v) for v in node.elts]
    return "<expr:" + ast.unparse(node) + ">"


def is_lang_dict(node) -> bool:
    return (isinstance(node, ast.Dict) and len(node.keys) >= 2
            and all(isinstance(k, ast.Constant) and k.value in LANGS for k in node.keys))


def scan():
    entries = []
    for path in source_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        rel = path.relative_to(BACKEND).as_posix()

        defaults, wrapped = {}, set()

        def visit(node, func, parent):
            for child in ast.iter_child_nodes(node):
                inner = func
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    inner = f"{func}.{child.name}" if func else child.name
                # {"hi": ..., "bn": ...}.get(lang, "Default"): the default is the en text
                if (isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and child.func.attr == "get"
                        and is_lang_dict(child.func.value) and len(child.args) == 2):
                    defaults[id(child.func.value)] = value(child.args[1])
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Name) and child.func.id in ("lt", "data"):
                    wrapped.update(id(a) for a in child.args)
                if is_lang_dict(child):
                    data = {k.value: value(v) for k, v in zip(child.keys, child.values)}
                    if id(child) in defaults and "en" not in data:
                        data["en"] = defaults[id(child)]
                    entries.append({"file": rel, "inline": bool(func), "where": func or "(module)", "text": data,
                                    "wrapped": id(child) in wrapped})
                visit(child, inner, node)
        visit(tree, "", None)
    return entries


def key(entry) -> str:
    return json.dumps(entry["text"], ensure_ascii=False, sort_keys=True)


def stats(entries) -> dict:
    return {"dicts": len(entries), "module_level": sum(1 for e in entries if not e["inline"]),
            "inline_literals": sum(1 for e in entries if e["inline"]),
            "inline_converted": sum(1 for e in entries if e["inline"] and e["wrapped"])}


def main() -> int:
    entries = scan()
    entries.sort(key=lambda e: (key(e), e["file"]))
    s = stats(entries)
    if "--stats" in sys.argv:
        print(s)
        return 0
    if "--write" in sys.argv:
        FIXTURE.write_text(json.dumps({"stats": s, "values": [key(e) for e in entries],
                                       "locations": [f'{e["file"]}::{e["where"]}' for e in entries]},
                                      ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {FIXTURE.name}: {s}")
        return 0
    golden = json.loads(FIXTURE.read_text(encoding="utf-8"))
    # the language REGISTRY ({"hi": Language(...), ...}) is not text: its entries change when a language is added
    registry = lambda k: "<expr:Language(" in k
    want = Counter(k for k in golden["values"] if not registry(k))
    have = Counter(k for k in (key(e) for e in entries) if not registry(k))
    golden["stats"]["dicts"] = sum(want.values())
    s["dicts"] = sum(have.values())
    failed = 0

    def check(name, ok, detail=""):
        nonlocal failed
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {detail}"))
        failed += 0 if ok else 1

    check(f"every one of the {golden['stats']['dicts']} golden dicts is still there, word for word",
          not (want - have), [k[:90] for k in list(want - have)[:5]])
    check("no dict was added or changed (hi/en/bn tables only grow through packs, never here)",
          not (have - want), [k[:90] for k in list(have - want)[:5]])
    check(f"the number of dicts is the same ({golden['stats']['dicts']})", s["dicts"] == golden["stats"]["dicts"], s)
    print(f"stats now {s}; golden {golden['stats']}")
    print(f"inline literals converted to lt() / data() calls: {s['inline_converted']} of {s['inline_literals']}")
    if "--strict" in sys.argv:
        check("every inline literal goes through lt() / data() (so a pack can add a language to it)",
              s["inline_converted"] == s["inline_literals"], s)
    print(f"\n{failed} check(s) failed" if failed else "\nAll checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
