"""POST /api/voice/token: a LiveKit token for a fresh room, for the logged-in user.

Mounted in main.py with `app.include_router(build_token_router(get_current_user))`.
It's a factory because get_current_user lives in main.py (importing main here would be circular).

Keys come from backend/.env (database.py already loads it): LIVEKIT_URL,
LIVEKIT_API_KEY, LIVEKIT_API_SECRET. The secret and the token are never logged.
"""

import os
import secrets
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException
from livekit.api import AccessToken, RoomAgentDispatch, RoomConfiguration, VideoGrants

from models import AuthUser

# Must match @server.rtc_session(agent_name=...) in livekit_voice/agent.py.
AGENT_NAME = "cruiser-agent"


def build_token_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/voice/token")
    def voice_token(user: AuthUser = Depends(get_current_user)) -> dict:
        # TODO: per-user rate limit (each token can start a paid LiveKit + agent session),
        #       and trip-ownership checks once the agent gets a trip_id.
        url = os.getenv("LIVEKIT_URL")
        key = os.getenv("LIVEKIT_API_KEY")
        secret = os.getenv("LIVEKIT_API_SECRET")
        if not (url and key and secret):
            raise HTTPException(status_code=503, detail="Voice isn't available right now")

        room = "voice-" + secrets.token_hex(6)  # a new room every call
        token = (
            AccessToken(key, secret)
            .with_identity(user.id)  # identity = the session user, never a request param
            .with_grants(
                VideoGrants(room_join=True, room=room, can_publish=True, can_subscribe=True)
            )
            # Explicit dispatch: creating this room sends a job to "cruiser-agent".
            .with_room_config(
                RoomConfiguration(agents=[RoomAgentDispatch(agent_name=AGENT_NAME)])
            )
            .to_jwt()
        )
        return {"url": url, "token": token, "room": room}

    return router
