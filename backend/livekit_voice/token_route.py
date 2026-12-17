"""POST /api/voice/token: a LiveKit token for a fresh room, for the logged-in user.

Mounted in main.py with `app.include_router(build_token_router(get_current_user))`.
It's a factory because get_current_user lives in main.py (importing main here would be circular).

Keys come from backend/.env (database.py already loads it): LIVEKIT_URL,
LIVEKIT_API_KEY, LIVEKIT_API_SECRET. The secret and the token are never logged.

Optional body {"trip_id": "..."}: must be the user's own trip (ownership.find_owned_trip), else 404.
The checked trip id and the user id go to the agent in the dispatch metadata, which only the server
can set; the browser can't change it. Later trip changes come from the page only as a hint that the backend
ownership-checks again on every turn (brain_route.py).

Who may use it: only with MIC_OPTION=livekit (step 10: the kill switch; any other value -> everyone gets 403), and
only the user ids in LIVEKIT_VOICE_ALLOWED_USERS (comma-separated, backend/.env). Fails closed: unset or empty ->
everyone gets 403. Then at most TOKENS_PER_MINUTE tokens a minute per user (each token starts a paid LiveKit + agent
session); Redis down -> 503 (fails closed).

GET /api/voice/engine (step 10): which mic the page uses for the logged-in user: {"engine": "livekit"} only when
MIC_OPTION=livekit AND the user is allowed AND LiveKit is configured (LIVEKIT_URL / _API_KEY / _API_SECRET and
AGENT_INTERNAL_SECRET); else {"engine": "normal"} (the push-to-talk mic over /ws/voice). It never says which
condition failed. Same login and rate-limit style (ENGINE_PER_MINUTE a minute per user; Redis down -> 503, the page
then uses normal).

Echo mode (VOICE_ECHO_MODE=1, livekit_voice/echo_config.py; the agent must run with it too): the token route skips the
LIVEKIT_VOICE_ALLOWED_USERS allowlist, the trip lookup and ownership check, and the Redis rate limiter; login and the
MIC_OPTION kill switch stay. Its answer adds "echo": the mode. /api/voice/engine says "livekit" without the allowlist
and without AGENT_INTERNAL_SECRET (echo mode never calls the backend's brain), and adds "echo" too.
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
from livekit_voice import echo_config
from models import AuthUser
from ownership import find_owned_trip

# Must match @server.rtc_session(agent_name=...) in livekit_voice/agent.py. Tokens dispatch to echo_config.agent_name()
# (LIVEKIT_AGENT_NAME, default this one).
AGENT_NAME = "cruiser-agent"
TOKENS_PER_MINUTE = 10
ENGINE_PER_MINUTE = 30


def allowed_users() -> set:
    """LIVEKIT_VOICE_ALLOWED_USERS as a set; empty when unset (= nobody)."""
    return {u.strip() for u in (os.getenv("LIVEKIT_VOICE_ALLOWED_USERS") or "").split(",") if u.strip()}


def mic_option() -> str:
    """MIC_OPTION: "livekit" only when set to exactly that (case and spaces ignored); anything else is "normal"."""
    return "livekit" if (os.getenv("MIC_OPTION") or "").strip().lower() == "livekit" else "normal"


def livekit_configured() -> bool:
    """Everything a LiveKit session needs from this backend: the LiveKit keys and the agent secret (without it every
    brain call fails)."""
    return all((os.getenv(name) or "").strip() for name in
               ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "AGENT_INTERNAL_SECRET"))


def livekit_keys_set() -> bool:
    return all((os.getenv(name) or "").strip() for name in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"))


def engine_for(user_id: str) -> str:
    if echo_config.echo_mode() is not None:   # echo mode: no allowlist, no agent secret (no brain calls)
        return "livekit" if (mic_option() == "livekit" and livekit_keys_set()) else "normal"
    return "livekit" if (mic_option() == "livekit" and user_id in allowed_users() and livekit_configured()) else "normal"


def _rate_limited(kind: str, user_id: str, per_minute: int) -> Optional[int]:
    """None if allowed; else the HTTP status (429 over the limit, 503 Redis unavailable: fails closed)."""
    from rate_limiter import check_ws_rate_limit_sync
    from redis_client import redis_conn
    try:
        return None if check_ws_rate_limit_sync(redis_conn, kind, user_id, per_minute, 60) is None else 429
    except Exception:
        return 503


def _token_rate_limited(user_id: str) -> Optional[int]:
    return _rate_limited("livekit_token", user_id, TOKENS_PER_MINUTE)


class TokenIn(BaseModel):
    trip_id: Optional[str] = Field(default=None, max_length=80)


def build_token_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.get("/api/voice/engine")
    def voice_engine(user: AuthUser = Depends(get_current_user)) -> dict:
        limited = _rate_limited("voice_engine", user.id, ENGINE_PER_MINUTE)
        if limited == 429:
            raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")
        if limited:
            raise HTTPException(status_code=503, detail="Voice isn't available right now")
        echo = echo_config.echo_mode()
        return {"engine": engine_for(user.id), **({"echo": echo} if echo else {})}

    @router.post("/api/voice/token")
    def voice_token(body: Optional[TokenIn] = Body(default=None),
                    user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
        if mic_option() != "livekit":       # the kill switch: MIC_OPTION=normal (or unset) -> no LiveKit for anyone
            raise HTTPException(status_code=403, detail="This voice mode isn't enabled for your account")
        echo = echo_config.echo_mode()      # VOICE_ECHO_MODE=1: no allowlist, no rate limit, no trip
        if echo:
            return _token_for(user.id, None, echo)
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
        return _token_for(user.id, trip_id, None)

    def _token_for(user_id: str, trip_id: Optional[str], echo: Optional[str]) -> dict:
        url = os.getenv("LIVEKIT_URL")
        key = os.getenv("LIVEKIT_API_KEY")
        secret = os.getenv("LIVEKIT_API_SECRET")
        if not (url and key and secret):
            raise HTTPException(status_code=503, detail="Voice isn't available right now")
        room = "voice-" + secrets.token_hex(6)  # a new room every call
        token = (
            AccessToken(key, secret)
            .with_identity(user_id)  # identity = the session user, never a request param
            .with_grants(
                VideoGrants(room_join=True, room=room, can_publish=True, can_subscribe=True,
                            can_update_own_metadata=False)
            )
            # Explicit dispatch: creating this room sends a job to "cruiser-agent", with the checked
            # user and trip in its metadata (server-signed; the agent reads ctx.job.metadata).
            .with_room_config(
                RoomConfiguration(agents=[RoomAgentDispatch(
                    agent_name=echo_config.agent_name(), metadata=json.dumps({"user_id": user_id, "trip_id": trip_id}))])
            )
            .to_jwt()
        )
        return {"url": url, "token": token, "room": room, "trip_id": trip_id, **({"echo": echo} if echo else {})}

    return router
