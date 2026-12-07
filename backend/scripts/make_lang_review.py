"""
Writes docs/lang_review/<code>.md: every string and word list of a language pack, for a native speaker to review.
No network. Run from backend/:  python -m scripts.make_lang_review ta [ml te ...]

The Roman column is made by a simple letter-by-letter transliteration: a reading aid, not how Sarvam spells it.
"""
import ast
import importlib
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
OUT = BACKEND.parent / "docs" / "lang_review"

# Indic Unicode blocks share one layout, so one table (offsets from the block start) reads them all
_V = {0x05: "a", 0x06: "aa", 0x07: "i", 0x08: "ee", 0x09: "u", 0x0A: "oo", 0x0B: "ri", 0x0E: "e", 0x0F: "e", 0x10: "ai",
      0x12: "o", 0x13: "o", 0x14: "au"}
_S = {0x3E: "aa", 0x3F: "i", 0x40: "ee", 0x41: "u", 0x42: "oo", 0x43: "ri", 0x46: "e", 0x47: "e", 0x48: "ai", 0x4A: "o",
      0x4B: "o", 0x4C: "au", 0x57: "au"}
_C = dict(zip(range(0x15, 0x3A), ["k", "kh", "g", "gh", "ng", "ch", "chh", "j", "jh", "nj", "t", "th", "d", "dh", "n",
                                  "t", "th", "d", "dh", "n", "n", "p", "ph", "b", "bh", "m", "y", "r", "r", "l", "l",
                                  "zh", "v", "sh", "sh", "s", "h"]))
_OTHER = {0x01: "n", 0x02: "m", 0x03: "h", 0x7A: "n", 0x7B: "n", 0x7C: "r", 0x7D: "l", 0x7E: "l", 0x70: "n", 0x71: "",
          0x5C: "r"}
_EXPLICIT_A = (0x0B80, 0x0C00, 0x0C80, 0x0D00)


def roman(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        c = ord(text[i])
        if not 0x0900 <= c <= 0x0D7F:
            out.append(text[i])
            i += 1
            continue
        base, off = c & ~0x7F, c & 0x7F
        nxt = ord(text[i + 1]) if i + 1 < len(text) else 0
        n_off = nxt & 0x7F if nxt & ~0x7F == base else None
        if off in _C:
            if n_off == 0x3C:
                i += 1
                nxt = ord(text[i + 1]) if i + 1 < len(text) else 0
                n_off = nxt & 0x7F if nxt & ~0x7F == base else None
            if n_off == 0x4D:
                out.append(_C[off])
                i += 2
            elif n_off in _S:
                out.append(_C[off] + _S[n_off])
                i += 2
            else:       # inherent "a"; north Indian scripts drop it at the end of a word
                final = n_off is None or n_off not in (0x01, 0x02, 0x03) and n_off not in _C and n_off not in _V
                out.append(_C[off] + ("" if final and base not in _EXPLICIT_A and base != 0x0B00 else "a"))
                i += 1
        else:
            out.append(_V.get(off) or _S.get(off) or _OTHER.get(off, ""))
            i += 1
    return "".join(out)


def esc(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def english_sources(pack) -> dict:
    en = {}
    for ref, value in pack.TABLES.items():
        module, _, name = ref.partition(":")
        target = getattr(importlib.import_module(module), name)
        if isinstance(value, dict):
            for field in value:
                if isinstance(target.get("en"), dict):
                    en[f"{ref}[{field}]"] = target["en"].get(field, "")
                elif isinstance(target.get(field), dict):
                    en[f"{ref}[{field}]"] = target[field].get("en", "")
        elif isinstance(target, dict):
            en[ref] = target.get("en", "")

    def unparse(node) -> str:
        if isinstance(node, ast.Constant):
            return str(node.value)
        if isinstance(node, ast.JoinedStr):
            return "".join(str(p.value) if isinstance(p, ast.Constant) else "{" + ast.unparse(p.value) + "}"
                           for p in node.values)
        return ast.unparse(node)

    for path in list(BACKEND.glob("*.py")) + list(BACKEND.glob("voice/**/*.py")):
        if "lang_packs" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("lt", "data")
                    and node.args and isinstance(node.args[0], ast.Constant)):
                for d in (a for a in node.args[1:] if isinstance(a, ast.Dict)):
                    for k, v in zip(d.keys, d.values):
                        if isinstance(k, ast.Constant) and k.value == "en":
                            en.setdefault(node.args[0].value, unparse(v))
    return en


ENGLISH_LINES = {"ack": "One second. (after a slow turn)", "stt_failed": "Sorry, I didn't catch that.",
                 "backend_failed": "Sorry, no answer right now. Try again shortly.",
                 "stt_limit": "This voice session reached its limit; the mic is turning off."}


def render(code: str) -> str:
    from voice.languages import _ALL_LANGUAGES
    from voice.lang_packs import pack_module
    pack, entry = pack_module(code), _ALL_LANGUAGES[code]
    en = english_sources(pack)
    name = entry.name.replace(" (beta)", "")
    out = [f"# {name} ({code}) strings for review", "",
           f"From `backend/voice/lang_packs/{code}.py`. **Not reviewed by a native speaker.** Voice: `{entry.speaker}`.",
           "Please check: is it the way people speak (not bookish), is it short, and do the word lists have the words you",
           "would say? The Roman column is a letter-by-letter reading aid. `{x}` is filled in while the app runs.", ""]

    def section(title, rows):
        out.extend([f"## {title}", "", f"| key | English meaning | {name} | Roman (approx.) |", "|---|---|---|---|"])
        out.extend(f"| {esc(k)} | {esc(e)} | {esc(t)} | {esc(roman(t))} |" for k, e, t in rows)
        out.append("")

    rows = []
    for ref, value in pack.TABLES.items():
        if isinstance(value, dict):
            rows += [(f"{ref}[{f}]", en.get(f"{ref}[{f}]", ""), t) for f, t in value.items()]
        elif value:
            rows.append((ref, en.get(ref, ""), value))
    section("Fixed replies", rows)
    section("Inline replies", [(k, en.get(k, ""), t) for k, t in pack.STRINGS.items()])
    days = pack.DATA["lookups.day_words.1"]
    section("Day words and months", [(f"day {k}", ["today", "tomorrow", "day after tomorrow"][k], t) for k, t in days.items()]
            + [(f"month {i}", str(i), m) for i, m in enumerate(pack.MONTHS, 1)])
    section("Pre-made audio lines (make_acks.py)", [("ack", ENGLISH_LINES["ack"], pack.ACK)]
            + [(k, ENGLISH_LINES[k], t) for k, t in pack.LINES.items()])
    section("Phrases to speak when testing", [(kind, meaning, text) for kind, meaning, text in pack.SPEAK])

    def flat(value) -> str:
        def one(x):
            if isinstance(x, tuple) and x and isinstance(x[0], tuple):
                return " ".join(x[0]) + " → " + str(x[1])
            return "(" + " ".join(map(str, x)) + ")" if isinstance(x, tuple) else str(x)
        if isinstance(value, dict):
            if any(isinstance(v, (list, set, tuple)) for v in value.values()):
                return "; ".join(f"{k}: " + " ".join(map(str, v)) for k, v in value.items())
            return " ".join(f"{k}={v}" for k, v in value.items())
        return " ".join(one(x) for x in value)

    out.extend(["## Word lists (what the app listens for)", "",
                "The key names the list in the code. Long number lists are cut.", "", "| list | words |", "|---|---|"])
    for ref, value in pack.WORDS.items():
        text = flat(value)
        out.append(f"| {esc(ref)} | {esc(text[:900] + ('…' if len(text) > 900 else ''))} |")
    return "\n".join(out) + "\n"


def main(argv) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for code in argv:
        os.environ["VOICE_BETA_LANGUAGES"] = code
        (OUT / f"{code}.md").write_text(render(code), encoding="utf-8", newline="\n")
        print(f"wrote docs/lang_review/{code}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
