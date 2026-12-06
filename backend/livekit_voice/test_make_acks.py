"""make_acks.py safety, no network: --help and every error path make no Sarvam call; a paid call needs --lang AND --yes.
Run from backend/livekit_voice:  .venv\Scripts\python test_make_acks.py"""
import sys
from unittest import mock

import make_acks as M

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if not cond and detail != "" else ""))


for argv, want in (([], "help"), (["--help"], "help"), (["-h"], "help"), (["--list"], "list"),
                   (["--lang", "ta"], "plan"), (["--lang=hi,en"], "plan"), (["--lang", "ta", "--yes"], "make"),
                   (["--yes"], "error"), (["--bogus"], "error"), (["ta"], "error"), (["--list", "--yes"], "error"),
                   (["--lang"], "error"), (["--lang", "ta", "--yes", "--all"], "error")):
    mode = M.parse(argv)[0]
    check(f"parse {argv} -> {want}", mode.split(":")[0] == want, mode)

import acks
calls = []
with mock.patch.object(acks.tts_live, "synthesize", side_effect=lambda *a, **k: calls.append(a)):
    for argv in ([], ["--help"], ["--list"], ["--yes"], ["--bogus"], ["--lang", "ta"], ["--lang", "zz", "--yes"]):
        M.main(argv)
    check("no Sarvam call for help / list / errors / plan / unknown language", calls == [], calls)
    todo = acks.missing({"zz"})
    check("missing() for an unknown language is empty", todo == [], todo)
    M.main(["--lang", "hi", "--yes"])
    check("--lang hi --yes: every file exists, so still no call", calls == [], calls)
print(f"\n{results.count(False)} check(s) failed" if False in results else f"\nAll {len(results)} checks passed")
sys.exit(1 if False in results else 0)
