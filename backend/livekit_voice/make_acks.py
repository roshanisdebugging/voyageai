"""Makes the cached acknowledgement audio once (acks.py). Run from backend/livekit_voice with the agent venv:

    .venv\\Scripts\\python make_acks.py

At most one short Sarvam TTS call per language whose file is missing (about 10-15 characters each); files that
already exist for the current voice cost nothing. Run it again after changing the TTS voice, model, pace, sample
rate or an ACK_TEXT_* setting. Prints durations only, never the key.
"""
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")

import acks  # noqa: E402

if __name__ == "__main__":
    for lang, outcome in acks.make().items():
        print(f"{lang}: {outcome}")
