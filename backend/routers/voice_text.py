"""Typed voice turns, for when the live mic can't be used: /api/voice/text/turn, /control and /end.

The same code as the LiveKit agent's /internal/voice/* routes (livekit_voice/brain_route.py), except that the user is
the session's, never a request field. Login required. No speech: the reply is text only.

Limits: the voice limits per user (15 a minute, 100 a day; the same counters as spoken turns), then a daily ceiling
over all users, because this route puts our OpenAI key behind every login. VOICE_TEXT_GLOBAL_PER_DAY (default 2000,
0 = no typed turns at all) counts typed turns only, per India day, in Redis; if Redis can't be reached no turn runs.

Mounted in main.py."""

import logging
import os
from typing import Callable, Optional, Tuple

from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel, Field

from deps import general_limiter
from livekit_voice import brain_route as brain
from models import AuthUser
from voice import messages as m

logger = logging.getLogger("voice")

DEFAULT_GLOBAL_PER_DAY = 2000
BUSY_CODE = "voice_busy"
BUSY_MESSAGE = "Voice is busy right now. Please try again later."
CONVERSATION_ID = r"^[A-Za-z0-9_-]+$"


class TextTurnRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100, pattern=CONVERSATION_ID)
    text: str = Field(min_length=1, max_length=1000, pattern=r"\S")
    # Hints from the page, checked by the brain exactly as the agent's (the trip is ownership-checked).
    trip_id: Optional[str] = Field(default=None, max_length=80)
    screen: Optional[str] = Field(default=None, max_length=200)
    location: Optional[dict] = None
    screen_place: Optional[dict] = None
    voice_language: Optional[str] = Field(default=None, max_length=16)


class TextControlRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100, pattern=CONVERSATION_ID)
    kind: str = Field(pattern="^(confirm|cancel|draft_done)$")
    pending_id: Optional[str] = Field(default=None, max_length=40)
    trip_id: Optional[str] = Field(default=None, max_length=80)
    voice_language: Optional[str] = Field(default=None, max_length=16)


class TextEndRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100, pattern=CONVERSATION_ID)


def global_per_day() -> int:
    try:
        value = int(os.getenv("VOICE_TEXT_GLOBAL_PER_DAY") or DEFAULT_GLOBAL_PER_DAY)
    except ValueError:
        return DEFAULT_GLOBAL_PER_DAY
    return value if value >= 0 else DEFAULT_GLOBAL_PER_DAY


def check_global_ceiling() -> Optional[Tuple[str, str]]:
    """Counts one typed turn. None if it may run, else (code, message). Fails closed."""
    from redis_client import redis_conn
    from trip_lifecycle import today_ist
    limit = global_per_day()
    key = f"voice:text:global:{today_ist()}"
    try:
        used = redis_conn.incr(key)
        if used == 1:
            redis_conn.expire(key, 2 * 86_400)
    except Exception as err:
        logger.warning("[VOICE] text ceiling check failed: %s", type(err).__name__)
        return m.ErrorCode.UNAVAILABLE, m.ERROR_MESSAGES[m.ErrorCode.UNAVAILABLE]
    if used <= limit:
        return None
    if used == limit + 1:
        logger.warning("[VOICE] text ceiling reached: %s typed turns today", limit)
    return BUSY_CODE, BUSY_MESSAGE


def build_voice_text_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/voice/text/turn")
    async def voice_text_turn(req: TextTurnRequest, background: BackgroundTasks,
                              user: AuthUser = Depends(get_current_user)) -> dict:
        body = brain.TurnIn(user_id=user.id, utterance_id="text", **req.model_dump())
        out = await brain.run_voice_turn(body, background, after_limits=check_global_ceiling)
        out.pop("detail", None)                     # exception class and file:line: for the server log, not the public
        if out.get("reply"):
            out["reply"].pop("error_detail", None)
        return out

    @router.post("/api/voice/text/control", dependencies=[Depends(general_limiter)])
    async def voice_text_control(req: TextControlRequest, user: AuthUser = Depends(get_current_user)) -> dict:
        return await brain.run_voice_control(brain.ControlIn(user_id=user.id, **req.model_dump()))

    @router.post("/api/voice/text/end", dependencies=[Depends(general_limiter)])
    async def voice_text_end(req: TextEndRequest, user: AuthUser = Depends(get_current_user)) -> dict:
        return await brain.run_voice_end(brain.EndIn(user_id=user.id, conversation_id=req.conversation_id))

    return router
