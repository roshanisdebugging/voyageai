"""POST /api/voice/token: a LiveKit token for a fresh room, for the logged-in user.

Mounted in main.py with `app.include_router(build_token_router(get_current_user))`.
It's a factory because get_current_user lives in main.py (importing main here would be circular).

Keys come from backend/.env (database.py already loads it): LIVEKIT_URL,
LIVEKIT_API_KEY, LIVEKIT_API_SECRET. The secret and the token are never logged.

Optional body {"trip_id": "..."}: must be the user's own trip (ownership.find_owned_trip), else 404.
The checked trip id and the user id go to the agent in the dispatch metadata, which only the server
can set; the browser can't change it. Later trip changes come from the page only as a hint that the backend
ownership-checks again on every turn (brain_route.py).

Who may use it: only the user ids in LIVEKIT_VOICE_ALLOWED_USERS (comma-separated, backend/.env). Fails closed:
unset or empty -> everyone gets 403. Then at most TOKENS_PER_MINUTE tokens a minute per user (each token starts a
paid LiveKit + agent session); Redis down -> 503 (fails closed).
"""

import json
import os
import secrets
from typing import Callable, Optional

from fastapi import APIRouter, Body, Depends, HTTPException
from livekit.api import AccessToken, RoomAgentDispatch, RoomConfiguration, VideoGrants
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from models import AuthUser
from ownership import find_owned_trip

# Must match @server.rtc_session(agent_name=...) in livekit_voice/agent.py.
AGENT_NAME = "cruiser-agent"
TOKENS_PER_MINUTE = 10


def allowed_users() -> set:
    """LIVEKIT_VOICE_ALLOWED_USERS as a set; empty when unset (= nobody)."""
    return {u.strip() for u in (os.getenv("LIVEKIT_VOICE_ALLOWED_USERS") or "").split(",") if u.strip()}


def _token_rate_limited(user_id: str) -> Optional[int]:
    """None if allowed; else the HTTP status (429 over the limit, 503 Redis unavailable: fails closed)."""
    from rate_limiter import check_ws_rate_limit_sync
    from redis_client import redis_conn
    try:
        return None if check_ws_rate_limit_sync(redis_conn, "livekit_token", user_id, TOKENS_PER_MINUTE, 60) is None else 429
    except Exception:
        return 503


class TokenIn(BaseModel):
    trip_id: Optional[str] = Field(default=None, max_length=80)


def build_token_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/voice/token")
    def voice_token(body: Optional[TokenIn] = Body(default=None),
                    user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
        if user.id not in allowed_users():   # fail closed: unset / empty list -> nobody
            raise HTTPException(status_code=403, detail="This voice mode isn't enabled for your account")
        limited = _token_rate_limited(user.id)
        if limited == 429:
            raise HTTPException(status_code=429, detail="Too many voice sessions. Try again in a minute.")
        if limited:
            raise HTTPException(status_code=503, detail="Voice isn't available right now")
        url = os.getenv("LIVEKIT_URL")
        key = os.getenv("LIVEKIT_API_KEY")
        secret = os.getenv("LIVEKIT_API_SECRET")
        if not (url and key and secret):
            raise HTTPException(status_code=503, detail="Voice isn't available right now")

        trip_id = None
        if body and body.trip_id:
            trip = find_owned_trip(db, body.trip_id, user.id)
            if not trip:  # someone else's or unknown: the same answer, so it never tells which
                raise HTTPException(status_code=404, detail="Trip not found")
            trip_id = trip.id  # normalized ID (the app sends it with or without "trip_")

        room = "voice-" + secrets.token_hex(6)  # a new room every call
        token = (
            AccessToken(key, secret)
            .with_identity(user.id)  # identity = the session user, never a request param
            .with_grants(
                VideoGrants(room_join=True, room=room, can_publish=True, can_subscribe=True,
                            can_update_own_metadata=False)
            )
            # Explicit dispatch: creating this room sends a job to "cruiser-agent", with the checked
            # user and trip in its metadata (server-signed; the agent reads ctx.job.metadata).
            .with_room_config(
                RoomConfiguration(agents=[RoomAgentDispatch(
                    agent_name=AGENT_NAME, metadata=json.dumps({"user_id": user.id, "trip_id": trip_id}))])
            )
            .to_jwt()
        )
        return {"url": url, "token": token, "room": room, "trip_id": trip_id}

    return router
