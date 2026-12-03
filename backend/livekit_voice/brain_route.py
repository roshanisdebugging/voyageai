"""Internal routes for the LiveKit agent worker (step 4): the voice brain, called over local HTTP.

    POST /internal/voice/turn     one transcript -> the same brain turn as /ws/voice (no TTS)
    POST /internal/voice/control  the Confirm card's confirm / cancel, and draft_done (as /ws/voice's messages)
    POST /internal/voice/end      the call ended: clear its memory / pending items (as /ws/voice on close)

Never public:
  1. the proxies return 404 for /internal/ (deploy/nginx/proxy.conf, and the local nginx; see README.md);
  2. a request carrying proxy headers (X-Forwarded-For, X-Real-IP, Forwarded) is refused here: the agent calls
     uvicorn directly on 127.0.0.1, so a proxied request is never the agent;
  3. X-Agent-Secret must equal AGENT_INTERNAL_SECRET (backend/.env), compared in constant time; unset -> 503.
The secret lets its holder act as any user (user_id comes from the agent), so it lives only in backend/.env.

The brain is reused, not copied: voice.pipeline.decide_reply (voice/agent.py run_agent, its tools, Redis memory
and pending items), and voice.ws's own trip-ownership check, location / screen-place checks, rate limits and
demo-minutes check.

Trust: user_id and conversation_id come from the agent (the server-signed dispatch and the room name). Everything
else that started in the browser (trip_id, screen, location, screen_place, voice_language: the page's
"voice_context" message, forwarded by the agent) is a hint, checked here exactly as /ws/voice checks its "start":
the trip is ownership-checked against user_id on every turn and every confirm (not the user's -> no trip).
"""

import hmac
import logging
import os
import time
from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from voice import languages as voice_languages
from voice import messages as m
from voice import pipeline
from voice.ws import _check_rate_limits, _demo_voice_message, _parse_location, _resolve_trip, _screen_place

logger = logging.getLogger("voice")  # has a handler (mount_voice); app loggers' INFO lines don't show
router = APIRouter(include_in_schema=False)

PROXY_HEADERS = ("x-forwarded-for", "x-real-ip", "forwarded")


class TurnIn(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)          # the LiveKit identity our token route set
    conversation_id: str = Field(min_length=1, max_length=100)  # the room name: memory lasts one call
    utterance_id: str = Field(min_length=1, max_length=40)      # for logs, e.g. "utt-003" or "utt-003+utt-004"
    text: str = Field(min_length=1, max_length=8000)
    language: Optional[str] = Field(default=None, max_length=16)  # STT language, e.g. "hi-IN"
    trip_id: Optional[str] = Field(default=None, max_length=80)   # token's or the page's hint; ownership checked here
    audio_ms: int = Field(default=0, ge=0, le=600_000)
    # The page's voice_context (hints, checked as /ws/voice's "start"): the screen, the device location
    # ({lat, lng, accuracy_m}), the place page on screen, the user's chosen voice language ("auto" / "hi" / ...).
    screen: Optional[str] = Field(default=None, max_length=200)
    location: Optional[dict] = None
    screen_place: Optional[dict] = None
    voice_language: Optional[str] = Field(default=None, max_length=16)


class ControlIn(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: str = Field(min_length=1, max_length=100)
    kind: str = Field(pattern="^(confirm|cancel|draft_done)$")
    pending_id: Optional[str] = Field(default=None, max_length=40)
    trip_id: Optional[str] = Field(default=None, max_length=80)   # the trip open now (hint, ownership checked)
    voice_language: Optional[str] = Field(default=None, max_length=16)


class EndIn(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: str = Field(min_length=1, max_length=100)


def _require_agent(request: Request, secret: Optional[str]) -> None:
    expected = os.getenv("AGENT_INTERNAL_SECRET") or ""
    if not expected:
        raise HTTPException(status_code=503, detail="not configured")
    if any(h in request.headers for h in PROXY_HEADERS):
        raise HTTPException(status_code=404, detail="Not Found")   # came through nginx / ngrok: not the agent
    if not secret or not hmac.compare_digest(secret.encode(), expected.encode()):
        raise HTTPException(status_code=403, detail="forbidden")


def _brain_language(code: Optional[str]) -> Optional[str]:
    """Sarvam's BCP-47 code ("hi-IN") -> the short code the brain gets from Whisper today ("hi")."""
    return code.split("-")[0].lower() if code else None


@router.post("/internal/voice/turn")
async def voice_turn(body: TurnIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    _require_agent(request, x_agent_secret)
    # The same per-user limits as a /ws/voice "start" (shared buckets: 15 a minute, 100 a day, fail closed).
    limited = await _check_rate_limits(body.user_id)
    if limited:
        return {"ok": False, "error": limited, "message": m.ERROR_MESSAGES.get(limited, "Voice error.")}
    demo_msg = await run_in_threadpool(_demo_voice_message, body.user_id)
    if demo_msg:
        return {"ok": False, "error": m.ErrorCode.DEMO_LIMIT, "message": demo_msg}
    await run_in_threadpool(_demo_voice_message, body.user_id, max(1, body.audio_ms // 1000))  # count the seconds

    trip = await run_in_threadpool(_resolve_trip, body.trip_id, body.user_id)  # not the user's -> no trip
    screen = (body.screen or "")[:200] or None
    ctx = pipeline.TurnContext(
        turn_id=pipeline.new_turn_id(), user_id=body.user_id, session_id=body.conversation_id,
        conversation_id=body.conversation_id, screen=screen, trip=trip,
        location=_parse_location(body.location),                  # India only, accuracy <= 1 km, else None
        screen_place=_screen_place(body.screen_place, screen),     # only on /details/<that place_id>
        language=voice_languages.normalize_choice(body.voice_language),
    )
    result = pipeline.TurnResult(turn_id=ctx.turn_id, ok=True, text=body.text,
                                 language=_brain_language(body.language), duration_ms=body.audio_ms)
    started = time.perf_counter()
    try:
        await run_in_threadpool(pipeline.decide_reply, ctx, result)   # never raises by design; guarded anyway
    except Exception as err:
        from voice.agent import crash_error_info
        logger.exception("[VOICE] livekit turn=%s utt=%s crashed", ctx.turn_id, body.utterance_id)
        return {"ok": False, "error": m.ErrorCode.TURN_CRASHED, "detail": crash_error_info(err)["detail"],
                "message": m.ERROR_MESSAGES.get(m.ErrorCode.TURN_CRASHED, "Voice error.")}
    brain_ms = int((time.perf_counter() - started) * 1000)
    if result.action == "error" or result.agent_error_code:
        logger.warning("[VOICE] livekit turn=%s utt=%s agent_error=%s action=%s", ctx.turn_id,
                       body.utterance_id, result.agent_error_code or "-", result.action)
    logger.info("[VOICE] livekit turn=%s utt=%s trip=%s loc=%s screen_place=%s lang=%s brain_ms=%s llm_ms=%s "
                "prep_ms=%s tool_ms=%s action=%s", ctx.turn_id, body.utterance_id, "yes" if trip else "no",
                "yes" if ctx.location else "no", "yes" if ctx.screen_place else "no", ctx.language, brain_ms,
                result.llm_ms, result.prep_ms, result.tool_ms, result.action)

    # /ws/voice's "reply" message without the audio fields (no TTS here); same field names.
    reply = m.reply(ctx.turn_id, result.reply_text or "", None, result.reply_mime, 0, result.ui_actions,
                    result.action, result.llm_ms, result.tool_ms, result.note, result.pending_confirmation,
                    note_attribution=result.note_attribution, error_code=result.agent_error_code,
                    error_detail=result.agent_error_detail)
    for key in ("type", "turn_id", "reply_audio_base64", "mime", "tts_ms"):
        reply.pop(key, None)
    # Step 5: the voice the agent speaks the reply in, by /ws/voice's rule (pipeline.make_reply): a chosen voice
    # language decides; on "auto" the reply's own words do (Hinglish -> hi-IN, plain English -> en-IN).
    from voice.lang import detect_lang
    from voice.tts import sarvam_language
    chosen = voice_languages.chosen(ctx.language)
    tts_language = sarvam_language(chosen.code if chosen is not None else detect_lang(result.reply_text, result.language))
    return {"ok": True, "brain_ms": brain_ms, "reply": reply, "tts_language": tts_language}


@router.post("/internal/voice/control")
async def voice_control(body: ControlIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    """/ws/voice's confirm / cancel / draft_done (voice/ws.py), for the agent. Same calls, same confirm_result."""
    _require_agent(request, x_agent_secret)
    from redis_client import redis_conn as rc
    from voice import agent as voice_agent
    lang = voice_languages.template_lang(body.voice_language, body.conversation_id) or "hi"
    if body.kind == "draft_done":
        await run_in_threadpool(voice_agent.cancel_trip, rc, body.user_id, body.conversation_id, lang)
        logger.info("[VOICE] livekit draft_done")
        return {"ok": True}
    if body.kind == "confirm":
        # A pending made for one trip is refused if another trip is open now (the open trip: ownership-checked).
        open_trip = await run_in_threadpool(_resolve_trip, body.trip_id, body.user_id)
        res = await run_in_threadpool(voice_agent.confirm_pending, rc, body.user_id, body.conversation_id, lang,
                                      body.pending_id, open_trip.id if open_trip else None)
        ok = res.action in voice_agent.CONFIRMED_ACTIONS
    else:
        res = await run_in_threadpool(voice_agent.cancel_pending, rc, body.user_id, body.conversation_id, lang)
        ok = True
    logger.info("[VOICE] livekit %s ok=%s action=%s", body.kind, ok, res.action)
    return {"ok": True, "result": m.confirm_result(body.pending_id, ok, res.reply_text, res.ui_actions)}


@router.post("/internal/voice/end")
async def voice_end(body: EndIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    _require_agent(request, x_agent_secret)
    # As /ws/voice when its socket closes: memory, map actions, draft and pending confirmation go with the call.
    await run_in_threadpool(pipeline.end_session, body.user_id, body.conversation_id, [body.conversation_id])
    logger.info("[VOICE] livekit session ended")
    return {"ok": True}
