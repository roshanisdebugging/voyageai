"""Makes the pre-made audio once (acks.py): the "Ek second." acks and the failure lines. Run from backend/livekit_voice
with the agent venv:

    .venv\Scripts\python make_acks.py --help                 # this text; NO Sarvam call
    .venv\Scripts\python make_acks.py --list                 # every text and whether its file exists; NO Sarvam call
    .venv\Scripts\python make_acks.py --lang ta             # shows how many Sarvam calls it WOULD make; makes nothing
    .venv\Scripts\python make_acks.py --lang ta --yes       # makes the missing files of those languages (PAID, one call each)

Languages are named explicitly (comma separated, e.g. --lang hi,en); there is no "all". Anything else on the command
line is an error and makes no call. Files that already exist for the current voice cost nothing. Run it again after
changing the TTS voice, model, pace, sample rate or an ACK_TEXT_* / LINE_* setting. Prints durations only, never the key.
"""
import sys
from pathlib import Path


def parse(argv):
    """-> (mode, langs). mode: help | list | plan | make | error:<why>. Never touches the network."""
    args = list(argv)
    if not args or "--help" in args or "-h" in args:
        return "help", []
    langs, yes, listing, i = [], False, False, 0
    while i < len(args):
        a = args[i]
        if a == "--list":
            listing = True
        elif a == "--yes":
            yes = True
        elif a == "--lang" and i + 1 < len(args):
            i += 1
            langs = [x.strip().lower() for x in args[i].split(",") if x.strip()]
        elif a.startswith("--lang="):
            langs = [x.strip().lower() for x in a[7:].split(",") if x.strip()]
        else:
            return f"error:unknown argument {a!r}", []
        i += 1
    if listing:
        return ("error:--list takes no other option", []) if (yes or langs) else ("list", [])
    if not langs:
        return "error:name the language(s) with --lang (for example --lang ta)", []
    return ("make" if yes else "plan"), langs


def main(argv) -> int:
    mode, langs = parse(argv)
    if mode == "help":
        print(__doc__)
        return 0
    if mode.startswith("error:"):
        print(mode[6:] + "\nNo Sarvam call was made. See --help.")
        return 2
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
    import acks
    if mode == "list":
        for key, text, exists in acks.listing():
            print(f"{key:24} {'exists ' if exists else 'MISSING'}  {text}")
        return 0
    known = {k.rsplit("-", 1)[1] for k, _t, _e in acks.listing()}
    if set(langs) - known:
        print(f"unknown language(s) {sorted(set(langs) - known)}; known: {sorted(known)}\nNo Sarvam call was made.")
        return 2
    todo = acks.missing(langs)
    if mode == "plan":
        print(f"Would make {len(todo)} Sarvam call(s) for {langs}: {todo}\nNothing was made. Add --yes to make them.")
        return 0
    print(f"Making {len(todo)} Sarvam call(s) for {langs}")
    for key, outcome in acks.make(langs=set(langs)).items():
        print(f"{key}: {outcome}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
