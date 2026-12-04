"""Makes the pre-made audio once (acks.py): the "Ek second." acks and the failure lines. Run from backend/livekit_voice
with the agent venv:

    .venv\\Scripts\\python make_acks.py           # makes the missing files
    .venv\\Scripts\\python make_acks.py --list    # prints every text and whether its file exists; NO Sarvam call

At most one short Sarvam TTS call per missing file; files that already exist for the current voice cost nothing. Run
it again after changing the TTS voice, model, pace, sample rate or an ACK_TEXT_* / LINE_* setting. Prints durations
only, never the key.
"""
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

import acks  # noqa: E402

if __name__ == "__main__":
    if "--list" in sys.argv:
        for key, text, exists in acks.listing():
            print(f"{key:24} {'exists ' if exists else 'MISSING'}  {text}")
    else:
        for key, outcome in acks.make().items():
            print(f"{key}: {outcome}")
