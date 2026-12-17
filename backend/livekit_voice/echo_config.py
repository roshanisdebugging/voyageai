"""Echo mode settings, read by the agent (agent.py) and the backend's token route (token_route.py).

VOICE_ECHO_MODE=1 takes trip / itinerary generation off the LiveKit voice path: the agent never imports or calls the
brain (/internal/voice/turn); it only proves the audio transport. Default 0 = today's behaviour, unchanged.

ECHO_MODE (read only when VOICE_ECHO_MODE=1):
  raw         mic PCM frames go straight back out on the agent's track. No VAD, STT or TTS; needs only LIVEKIT_URL /
              LIVEKIT_API_KEY / LIVEKIT_API_SECRET. Headphones required (it feeds back on speakers).
  fixed       VAD + Sarvam TTS: every utterance makes the agent say ECHO_FIXED_TEXT. No STT.
  transcript  VAD -> Sarvam STT -> the transcript is published -> Sarvam TTS speaks that exact transcript back.
              (the default)

A value that is not one of these is an error (raised at once), never quietly replaced by the default.
No imports beyond the standard library: the token route and the agent's raw mode both use it.
"""
import os
from typing import Optional

ECHO_MODES = ("raw", "fixed", "transcript")
DEFAULT_ECHO_MODE = "transcript"
DEFAULT_FIXED_TEXT = "Main aapki aawaz sun paa raha hoon."


class EchoConfigError(ValueError):
    pass


def echo_on() -> bool:
    """VOICE_ECHO_MODE=1 exactly (spaces ignored). Anything else (unset, 0, "true") = off."""
    return (os.getenv("VOICE_ECHO_MODE") or "0").strip() == "1"


def echo_mode() -> Optional[str]:
    """None when echo mode is off; else "raw" / "fixed" / "transcript". Raises EchoConfigError on a bad ECHO_MODE."""
    if not echo_on():
        return None
    mode = (os.getenv("ECHO_MODE") or DEFAULT_ECHO_MODE).strip().lower()
    if mode not in ECHO_MODES:
        raise EchoConfigError(f"ECHO_MODE={mode!r} is not one of {', '.join(ECHO_MODES)}")
    return mode


def agent_name() -> str:
    """LIVEKIT_AGENT_NAME (default "cruiser-agent"): the name the agent registers under and tokens dispatch to. Lets a
    test agent (e.g. echo mode) run next to the normal one without LiveKit sending rooms to the wrong worker. The
    backend's token route, dev_token.py and agent.py all read it."""
    return (os.getenv("LIVEKIT_AGENT_NAME") or "").strip() or "cruiser-agent"


def fixed_text() -> str:
    """ECHO_FIXED_TEXT, or the default line. Used by fixed mode and by the test page's "Speak test line"."""
    return (os.getenv("ECHO_FIXED_TEXT") or "").strip() or DEFAULT_FIXED_TEXT
