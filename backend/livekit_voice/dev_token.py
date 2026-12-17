"""A LiveKit room token for testing the voice transport, with no product dependencies.

Needs only LIVEKIT_URL, LIVEKIT_API_KEY and LIVEKIT_API_SECRET (from the shell, else backend/.env; the shell wins).
No FastAPI, no Postgres, no Redis, no login, no allowlist. The token dispatches the agent ("cruiser-agent") to a new
room, like /api/voice/token does, with {"user_id": <identity>} as the dispatch metadata (the agent accepts page
messages only from that identity).

    python dev_token.py                    # prints url, token, room and a test-page link
    python dev_token.py --json             # one JSON line: {"url", "token", "room", "identity"}
    python dev_token.py --page http://localhost:5173   # the test page's origin for the link (default this one)

Open the printed link: /dev/livekit-test?url=...&token=... joins with this token instead of asking the backend.
The token is a secret for its lifetime (TOKEN_TTL_S): don't paste it anywhere public.
"""
import argparse
import json
import os
import secrets
import sys
from datetime import timedelta
from pathlib import Path
from typing import Dict, Optional
from urllib.parse import urlencode

from livekit.api import AccessToken, RoomAgentDispatch, RoomConfiguration, VideoGrants

import echo_config   # agent_name(): LIVEKIT_AGENT_NAME, default "cruiser-agent" (the same as agent.py)

TOKEN_TTL_S = 3600
REQUIRED = ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET")


def load_env() -> None:
    """backend/.env if python-dotenv is installed (a variable already set in the shell wins). Optional on purpose."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def mint(room: Optional[str] = None, identity: Optional[str] = None, dispatch_agent: bool = True) -> Dict[str, str]:
    """-> {"url", "token", "room", "identity"}. Raises SystemExit naming the missing variables."""
    missing = [name for name in REQUIRED if not (os.getenv(name) or "").strip()]
    if missing:
        raise SystemExit(f"missing: {', '.join(missing)}")
    room = room or "voice-dev-" + secrets.token_hex(6)
    identity = identity or "dev-user-" + secrets.token_hex(4)
    token = (AccessToken(os.environ["LIVEKIT_API_KEY"].strip(), os.environ["LIVEKIT_API_SECRET"].strip())
             .with_identity(identity)
             .with_ttl(timedelta(seconds=TOKEN_TTL_S))
             .with_grants(VideoGrants(room_join=True, room=room, can_publish=True, can_subscribe=True,
                                      can_publish_data=True, can_update_own_metadata=False)))
    if dispatch_agent:
        token = token.with_room_config(RoomConfiguration(agents=[RoomAgentDispatch(
            agent_name=echo_config.agent_name(), metadata=json.dumps({"user_id": identity, "trip_id": None}))]))
    return {"url": os.environ["LIVEKIT_URL"].strip(), "token": token.to_jwt(), "room": room, "identity": identity}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print one JSON line")
    parser.add_argument("--page", default="http://localhost:5173", help="the test page's origin for the link")
    parser.add_argument("--room", default=None, help="room name (default: a new voice-dev-<hex>)")
    args = parser.parse_args()
    load_env()
    out = mint(room=args.room)
    if args.json:
        print(json.dumps(out))
        return
    print(f"url       {out['url']}")
    print(f"room      {out['room']}")
    print(f"identity  {out['identity']}")
    print(f"token     {out['token']}")
    print(f"test page {args.page.rstrip('/')}/dev/livekit-test?{urlencode({'url': out['url'], 'token': out['token']})}")
    print(f"(valid {TOKEN_TTL_S // 60} min; the agent must be running to join)", file=sys.stderr)


if __name__ == "__main__":
    main()
