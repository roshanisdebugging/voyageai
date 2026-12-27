"""Internal routes for the LiveKit agent worker (step 4): the voice brain, called over local HTTP.

    POST /internal/voice/turn     one transcript -> the same brain turn as /ws/voice (no TTS)
    POST /internal/voice/control  the Confirm card's confirm / cancel, and draft_done (as /ws/voice's messages)
    POST /internal/voice/debug_failure  test-only (VOICE_DEBUG_STORE): an STT / TTS failure, for voice_errors.md
    POST /internal/voice/end      the call ended: clear its memory / pending items (as /ws/voice on close)

Never public:
  1. the proxies return 404 for /internal/ (deploy/nginx/proxy.conf, and the local nginx; see README.md);
  2. a request carrying proxy headers (X-Forwarded-For, X-Real-IP, Forwarded) is refused here: the agent calls
     uvicorn directly on 127.0.0.1, so a proxied request is never the agent;
  3. X-Agent-Secret must equal AGENT_INTERNAL_SECRET (backend/.env), compared in constant time; unset -> 503.
The secret lets its holder act as any user (user_id comes from the agent), so it lives only in backend/.env.

The brain is reused, not copied: voice.pipeline.decide_reply (voice/agent.py run_agent, its tools, Redis memory
and pending items), and voice/http_guards.py's trip-ownership check, location / screen-place checks, rate limits and
demo-minutes check.

The text route (routers/voice_text.py: typed turns, for when the live mic can't be used) runs the same functions
(run_voice_turn, run_voice_control, run_voice_end) with the session's user.

Trust: user_id and conversation_id come from the agent (the server-signed dispatch and the room name). Everything
else that started in the browser (trip_id, screen, location, screen_place, voice_language: the page's
"voice_context" message, forwarded by the agent) is a hint, checked here exactly as /ws/voice checks its "start":
the trip is ownership-checked against user_id on every turn and every confirm (not the user's -> no trip).
"""

import asyncio
import base64
import hmac
import logging
import os
import time
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Optional, Tuple

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from voice import lang_packs, languages as voice_languages
from livekit_voice import beta_gate, roman_bn, turn_hints
from voice import debug_store, error_log
from voice import messages as m
from voice import pipeline
from voice.tools import save_day
from voice.http_guards import (_check_rate_limits, _demo_voice_message, _parse_location, _parse_origin_location,
                               _resolve_trip, _screen_place, install_voice_logging)

logger = logging.getLogger("voice")  # has a handler (install_voice_logging, below); app loggers' INFO lines don't show
# Step 9: tracebacks on the "voice" logger keep their frames but never the exception's message (it can quote the
# user's words). Logs only; every voice module shares the "voice" logger.
from voice import log_privacy  # noqa: E402

install_voice_logging()
log_privacy.install()
router = APIRouter(include_in_schema=False)

PROXY_HEADERS = ("x-forwarded-for", "x-real-ip", "forwarded")

# The LiveKit fast path (cuts 1-5). LIVEKIT_FAST=0 restores the previous LiveKit brain path exactly. /ws/voice never
# goes through this module, so it is unchanged either way.
#   - the trip's ownership check and its context load start at once, in one DB session, while the rate limits are
#     checked (the result is thrown away if the turn is refused); the trip is ownership-checked once, not twice;
#   - the context keeps loading while the agent reads its Redis state; the agent waits for it only when it needs it;
#   - answer_question: the shared Gemini skip, OpenAI straight away while it is on, the Guide history saved in the
#     background (tour_guide_service._voice_answer_fast).
_prefetch_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="lk-prefetch")


def fast_enabled() -> bool:
    return os.getenv("LIVEKIT_FAST", "1").strip() != "0"


def _prefetch(trip_id: Optional[str], user_id: str, trip_out: Future, ctx_out: Future) -> None:
    """Postgres: one statement (voice.context.load_owned_one_statement) -> trip_out (TripInfo or None: not the
    user's / deleted / bad id / no trip / error) and ctx_out (TripContext or None). Other databases (tests): one DB
    session, find_owned_trip once, then load(owned=row), as before. Never raises; both futures always end."""
    try:
        if not trip_id:
            trip_out.set_result(None)
            ctx_out.set_result(None)
            return
        import database
        from ownership import find_owned_trip
        from voice import context as trip_context
        if trip_context.one_statement_supported():
            # Postgres: ownership + context in one statement (ownership in its WHERE; not the user's -> no rows).
            # A DB error here goes to the except below: no trip, and the agent loads the context itself.
            row, ctx = trip_context.load_owned_one_statement(user_id, trip_id)
            trip_out.set_result(None if row is None else pipeline.TripInfo(
                title=(row.title or "")[:120], start_date=row.start_date, end_date=row.end_date, id=row.id))
            ctx_out.set_result(ctx)
            return
        with database.SessionLocal() as db:
            row = find_owned_trip(db, str(trip_id)[:80], user_id)
            if not row:
                trip_out.set_result(None)
                ctx_out.set_result(None)
                return
            trip_out.set_result(pipeline.TripInfo(title=(row.title or "")[:120], start_date=row.start_date,
                                                  end_date=row.end_date, id=row.id))
            try:
                ctx_out.set_result(trip_context.load(user_id, row.id, db=db, owned=row))
            except Exception as err:
                ctx_out.set_exception(err)   # the agent then loads it itself, as before
    except Exception as err:
        if not trip_out.done():
            trip_out.set_result(None)        # as _resolve_trip: any error -> no trip
        if not ctx_out.done():
            ctx_out.set_exception(err)


def _start_prefetch(trip_id: Optional[str], user_id: str) -> Tuple[Future, Future]:
    trip_out, ctx_out = Future(), Future()
    _prefetch_pool.submit(_prefetch, trip_id, user_id, trip_out, ctx_out)
    return trip_out, ctx_out


DEBUG_AUDIO_MAX_B64 = 26_000_000   # audio_ms's limit (10 minutes of PCM) in base64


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
    # Test-only (voice/debug_store.py): sent by the agent only while VOICE_DEBUG_STORE=true, ignored here otherwise.
    debug_audio_b64: Optional[str] = Field(default=None, max_length=DEBUG_AUDIO_MAX_B64)   # 16 kHz 16-bit mono PCM
    debug_stt_ms: int = Field(default=0, ge=0, le=600_000)
    debug_stt_model: Optional[str] = Field(default=None, max_length=60)
    debug_before_ms: int = Field(default=0, ge=0, le=600_000)     # speech ended -> this call
    short_answer: bool = False   # a very short sound, sent only because a yes / no question was open (turn_hints.py)


class ControlIn(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: str = Field(min_length=1, max_length=100)
    kind: str = Field(pattern="^(confirm|cancel|draft_done)$")
    pending_id: Optional[str] = Field(default=None, max_length=40)
    trip_id: Optional[str] = Field(default=None, max_length=80)   # the trip open now (hint, ownership checked)
    voice_language: Optional[str] = Field(default=None, max_length=16)


class InterruptedIn(BaseModel):
    """Step 7 stage 3: barge-in cut (or dropped) the reply of utterance_id after played_ms of its audio."""
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: str = Field(min_length=1, max_length=100)
    utterance_id: str = Field(min_length=1, max_length=40)
    played_ms: int = Field(ge=0, le=600_000)
    total_ms: Optional[int] = Field(default=None, ge=1, le=600_000)      # None: the stream was still arriving
    received_ms: Optional[int] = Field(default=None, ge=0, le=600_000)   # audio that had arrived by then


class DebugFailureIn(BaseModel):
    """Test-only: a failure only the agent sees (speech to text, or the spoken reply)."""
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: str = Field(min_length=1, max_length=100)
    utterance_id: str = Field(min_length=1, max_length=40)
    stage: str = Field(pattern="^(stt|tts)$")
    detail: str = Field(max_length=200)              # a code ("http_429 ..."), never words
    stt_model: Optional[str] = Field(default=None, max_length=60)
    audio_b64: Optional[str] = Field(default=None, max_length=DEBUG_AUDIO_MAX_B64)
    audio_ms: int = Field(default=0, ge=0, le=600_000)
    total_ms: int = Field(default=0, ge=0, le=600_000)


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


def _debug_save(audio_b64: Optional[str], ctx: pipeline.TurnContext, result: pipeline.TurnResult, total_ms: int) -> None:
    """Test-only, after the answer went out: the recording + row (voice/debug_store.py) and, for a failed turn,
    logs/voice_errors.md. Off (VOICE_DEBUG_STORE unset / false): nothing. Never raises."""
    if not debug_store.test_mode():
        return
    try:
        pcm = base64.b64decode(audio_b64 or "", validate=True)
    except ValueError:
        pcm = b""
    if not pcm and debug_store.enabled():
        logger.warning("[VOICE DEBUG STORE] turn=%s came without audio (is VOICE_DEBUG_STORE on for the agent too?)",
                       ctx.turn_id)
    pipeline.after_turn(pcm, ctx, result, total_ms)


def _brain_language(code: Optional[str]) -> Optional[str]:
    """Sarvam's BCP-47 code ("hi-IN") -> the short code the brain gets from Whisper today ("hi")."""
    return code.split("-")[0].lower() if code else None


def _takes_short_answer(body: TurnIn) -> bool:
    """A very short sound counts only while the question is still open and the words answer it. Blocking."""
    from redis_client import redis_conn as rc
    choice = voice_languages.normalize_choice(body.voice_language)
    text = body.text
    if voice_languages.chosen(choice) is not None and voice_languages.is_beta(choice):
        text = lang_packs.alias(choice, text)
    trip = _resolve_trip(body.trip_id, body.user_id)
    return turn_hints.is_answer(text) and turn_hints.expects_yes_no(rc, body.user_id, body.conversation_id, trip)


@router.post("/internal/voice/turn")
async def voice_turn(body: TurnIn, request: Request, background: BackgroundTasks,
                     x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    _require_agent(request, x_agent_secret)
    return await run_voice_turn(body, background)


async def run_voice_turn(body: TurnIn, background: BackgroundTasks,
                         after_limits: Optional[Callable[[], Optional[Tuple[str, str]]]] = None) -> dict:
    """One brain turn for body.user_id, which the caller has already authenticated: the agent's route above, or the
    text route (routers/voice_text.py, the session user). after_limits (blocking) runs once the per-user limits have
    passed; it returns None, or (error code, message) to refuse the turn."""
    entered = time.perf_counter()
    hints = save_day.enabled()     # off: no short answers, no language lock, the response as before
    if hints and body.short_answer and not await run_in_threadpool(_takes_short_answer, body):
        logger.info("[VOICE] livekit utt=%s short sound ignored (not an answer)", body.utterance_id)
        return {"ok": True, "ignored": True}
    fast = fast_enabled()
    # Fast: the trip check + its context start now, alongside the checks below (read-only; unused if refused).
    prefetch = _start_prefetch(body.trip_id, body.user_id) if fast else None
    # The same per-user limits as a /ws/voice "start" (shared buckets: 15 a minute, 100 a day, fail closed).
    limited = await _check_rate_limits(body.user_id)
    limits_done = time.perf_counter()
    if limited:
        return {"ok": False, "error": limited, "message": m.ERROR_MESSAGES.get(limited, "Voice error.")}
    refused = await run_in_threadpool(after_limits) if after_limits else None
    if refused:
        return {"ok": False, "error": refused[0], "message": refused[1]}
    demo_msg = await run_in_threadpool(_demo_voice_message, body.user_id)
    if demo_msg:
        return {"ok": False, "error": m.ErrorCode.DEMO_LIMIT, "message": demo_msg}
    await run_in_threadpool(_demo_voice_message, body.user_id, max(1, body.audio_ms // 1000))  # count the seconds
    demo_done = time.perf_counter()

    if prefetch is not None:
        trip = await asyncio.wrap_future(prefetch[0])               # not the user's -> no trip
    else:
        trip = await run_in_threadpool(_resolve_trip, body.trip_id, body.user_id)  # not the user's -> no trip
    trip_done = time.perf_counter()
    screen = (body.screen or "")[:200] or None
    ctx = pipeline.TurnContext(
        turn_id=pipeline.new_turn_id(), user_id=body.user_id, session_id=body.conversation_id,
        conversation_id=body.conversation_id, screen=screen, trip=trip,
        location=_parse_location(body.location),                  # India only, accuracy <= 1 km, else None
        origin_location=_parse_origin_location(body.location),    # also read in the last 10 minutes
        screen_place=_screen_place(body.screen_place, screen),     # only on /details/<that place_id>
        language=voice_languages.normalize_choice(body.voice_language),
        fast=fast, trip_ctx_future=prefetch[1] if prefetch is not None else None,
    )
    heard, held = body.language, None
    if hints and voice_languages.chosen(ctx.language) is None:      # "auto": a short utterance can't switch language
        from redis_client import redis_conn as rc
        heard, held = await run_in_threadpool(turn_hints.lock_language, rc, body.user_id, body.conversation_id,
                                              body.language, body.text, body.audio_ms)
    result = pipeline.TurnResult(turn_id=ctx.turn_id, ok=True, text=body.text,
                                 language=_brain_language(heard), duration_ms=body.audio_ms,
                                 stt_ms=body.debug_stt_ms, stt_provider="sarvam", stt_model=body.debug_stt_model)
    started = time.perf_counter()
    ask_again = False
    from voice.agent import SESSION_LANGUAGE
    SESSION_LANGUAGE.set(held)      # this request's context only; the threadpool call below carries it
    if roman_bn.is_bengali_turn(heard, ctx.language):
        # Sarvam writes Bengali in Roman letters; the voice code's Bengali words are in Bangla script (roman_bn.py).
        from redis_client import redis_conn as rc
        result.text, ask_again = await run_in_threadpool(roman_bn.prepare, rc, body.user_id, body.conversation_id,
                                                         body.text, trip)
    elif voice_languages.is_beta(ctx.language):
        # a beta language: an answer the code can't read at an open yes / no question is asked again (beta_gate.py)
        from redis_client import redis_conn as rc
        result.text = lang_packs.alias(ctx.language, body.text)     # e.g. Marathi "हो" (yes); this language's turns only
        ask_again = await run_in_threadpool(beta_gate.needs_reask, rc, body.user_id, body.conversation_id, result.text, trip)
    try:
        if ask_again:        # an unclear answer to an open yes / no question: nothing runs, the question stays
            from voice.agent import UNCLEAR_REPLY
            forced = voice_languages.template_lang(ctx.language, body.conversation_id)
            result.reply_text, result.action = UNCLEAR_REPLY[forced or "bn"], "unclear"
        else:
            await run_in_threadpool(pipeline.decide_reply, ctx, result)   # never raises by design; guarded anyway
    except Exception as err:
        from voice.agent import crash_error_info
        logger.exception("[VOICE] livekit turn=%s utt=%s crashed", ctx.turn_id, body.utterance_id)
        detail = crash_error_info(err)["detail"]
        result.action, result.agent_error_code, result.agent_error_detail = "error", m.ErrorCode.TURN_CRASHED, detail
        background.add_task(_debug_save, body.debug_audio_b64, ctx, result,
                            body.debug_before_ms + int((time.perf_counter() - entered) * 1000))
        return {"ok": False, "error": m.ErrorCode.TURN_CRASHED, "detail": detail,
                "message": m.ERROR_MESSAGES.get(m.ErrorCode.TURN_CRASHED, "Voice error.")}
    brain_ms = int((time.perf_counter() - started) * 1000)
    if result.reply_text:
        # Step 7 stage 3: the memory entry of this reply gets the utterance id the agent's Speaker uses (the last
        # piece's), so a barge-in can shorten it. Only if this turn saved it (acks, bookings... aren't kept).
        from redis_client import redis_conn as rc
        from voice import agent as voice_agent
        await run_in_threadpool(voice_agent.tag_last_reply, rc, body.user_id, body.conversation_id,
                                body.utterance_id.split("+")[-1], result.reply_text)
    if result.action == "error" or result.agent_error_code:
        logger.warning("[VOICE] livekit turn=%s utt=%s agent_error=%s action=%s", ctx.turn_id,
                       body.utterance_id, result.agent_error_code or "-", result.action)
    # Cut 0 (timings, logs only): pre_ms = before brain_ms (rate limits, demo minutes, trip ownership check).
    ms = lambda a, b: int((b - a) * 1000)
    pre_ms = ms(entered, started)
    logger.info("[VOICE] livekit turn=%s utt=%s trip=%s loc=%s screen_place=%s lang=%s brain_ms=%s llm_ms=%s "
                "prep_ms=%s tool_ms=%s action=%s pre_ms=%s fast=%s", ctx.turn_id, body.utterance_id,
                "yes" if trip else "no", "yes" if ctx.location else "no", "yes" if ctx.screen_place else "no",
                ctx.language, brain_ms, result.llm_ms, result.prep_ms, result.tool_ms, result.action, pre_ms,
                "on" if fast else "off")
    steps = {"limits": ms(entered, limits_done), "demo": ms(limits_done, demo_done), "trip": ms(demo_done, trip_done),
             **result.steps}
    logger.info("[VOICE] livekit turn=%s steps %s", ctx.turn_id, " ".join(f"{k}={v}" for k, v in steps.items()))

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
    tts_language = sarvam_language(chosen.code if chosen is not None
                                   else held or detect_lang(result.reply_text, result.language))
    if chosen is None:       # auto: detect_lang knows only Hindi / English; a Bangla reply gets the Bengali voice
        tts_language = roman_bn.reply_tts_language(result.reply_text) or tts_language
    out = {"ok": True, "brain_ms": brain_ms, "pre_ms": pre_ms, "reply": reply, "tts_language": tts_language}
    if hints:      # what the agent needs for its next utterance
        from redis_client import redis_conn as rc
        out["expects_yes_no"] = await run_in_threadpool(turn_hints.expects_yes_no, rc, body.user_id,
                                                        body.conversation_id, trip)
        if heard and chosen is None:
            out["session_language"] = heard
    result.tts_ms = None     # the agent speaks the reply later: no TTS time here
    background.add_task(_debug_save, body.debug_audio_b64, ctx, result,
                        body.debug_before_ms + int((time.perf_counter() - entered) * 1000))
    return out


@router.post("/internal/voice/debug_failure")
def voice_debug_failure(body: DebugFailureIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    """Test-only (VOICE_DEBUG_STORE=true; else nothing is written). stt: a failed row with its recording, and
    logs/voice_errors.md. tts: voice_errors.md only (the turn's row was already saved when the brain answered)."""
    _require_agent(request, x_agent_secret)
    if not debug_store.test_mode():
        return {"ok": True, "saved": False}
    ctx = pipeline.TurnContext(turn_id=pipeline.new_turn_id(), user_id=body.user_id, session_id=body.conversation_id,
                               conversation_id=body.conversation_id)
    if body.stage == "stt":
        _debug_save(body.audio_b64, ctx, pipeline.TurnResult(
            turn_id=ctx.turn_id, ok=False, duration_ms=body.audio_ms, stt_provider="sarvam", stt_model=body.stt_model,
            error_code=m.ErrorCode.STT_FAILED, error_detail=body.detail), body.total_ms)
        return {"ok": True, "saved": True}
    try:
        error_log.append(ctx, pipeline.TurnResult(turn_id=ctx.turn_id, ok=True, action="reply", tts_error=body.detail),
                         body.total_ms)
    except Exception as err:   # the error log must never break a call
        logger.warning("[VOICE] error log write failed for utt=%s: %s", body.utterance_id, type(err).__name__)
        return {"ok": True, "saved": False}
    return {"ok": True, "saved": True}


@router.post("/internal/voice/control")
async def voice_control(body: ControlIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    """/ws/voice's confirm / cancel / draft_done (voice/ws.py), for the agent. Same calls, same confirm_result."""
    _require_agent(request, x_agent_secret)
    return await run_voice_control(body)


async def run_voice_control(body: ControlIn) -> dict:
    """confirm / cancel / draft_done for body.user_id, already authenticated by the caller (see run_voice_turn)."""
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


@router.post("/internal/voice/reply_interrupted")
async def voice_reply_interrupted(body: InterruptedIn, request: Request,
                                  x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    """Step 7 stage 3 (LiveKit only; /ws/voice has no barge-in): the reply the user cut is kept in the conversation
    memory as roughly the part heard (played / total audio) + "[interrupted]", so the next turn knows what was said.
    Logs counts only, never the words."""
    _require_agent(request, x_agent_secret)
    from redis_client import redis_conn as rc
    from voice import agent as voice_agent
    res = await run_in_threadpool(voice_agent.mark_reply_interrupted, rc, body.user_id, body.conversation_id,
                                  body.utterance_id, body.played_ms, body.total_ms, body.received_ms)
    logger.info("[VOICE] livekit reply_interrupted utt=%s found=%s played_ms=%s total_ms=%s received_ms=%s "
                "kept=%s/%s chars", body.utterance_id, res["found"], body.played_ms, body.total_ms, body.received_ms,
                res["kept_chars"], res["total_chars"])
    return {"ok": True, "found": res["found"]}


def _warm_db() -> Optional[int]:
    import database
    from sqlalchemy import text
    started = time.perf_counter()
    try:
        with database.SessionLocal() as db:
            db.execute(text("SELECT 1")).scalar()
        return int((time.perf_counter() - started) * 1000)
    except Exception:
        return None


def _warm_redis() -> Optional[float]:
    started = time.perf_counter()
    try:
        from redis_client import redis_conn
        redis_conn.ping()
        return round((time.perf_counter() - started) * 1000, 1)
    except Exception:
        return None


@router.post("/internal/voice/warm")
async def voice_warm(request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    """Cut 5: the agent calls this once when a session starts, so the first turn doesn't pay for opening
    connections. Nothing is billed: OpenAI GET /v1/models (no tokens), DB SELECT 1 x2 (two pooled connections:
    the turn's and the background history write's; also wakes a suspended Neon), Redis PING. No Gemini, no TTS."""
    _require_agent(request, x_agent_secret)
    if not fast_enabled():
        return {"ok": True, "skipped": "LIVEKIT_FAST=0"}
    import openai_client
    started = time.perf_counter()
    openai_status, db1, db2, redis_ms = await asyncio.gather(
        run_in_threadpool(openai_client.warm), run_in_threadpool(_warm_db), run_in_threadpool(_warm_db),
        run_in_threadpool(_warm_redis))
    took = int((time.perf_counter() - started) * 1000)
    logger.info("[VOICE] livekit warm %s ms: openai=%s db=%s/%s ms redis=%s ms", took, openai_status, db1, db2, redis_ms)
    return {"ok": True, "ms": took, "openai": openai_status, "db_ms": [db1, db2], "redis_ms": redis_ms}


@router.post("/internal/voice/end")
async def voice_end(body: EndIn, request: Request, x_agent_secret: Optional[str] = Header(default=None)) -> dict:
    _require_agent(request, x_agent_secret)
    return await run_voice_end(body)


async def run_voice_end(body: EndIn) -> dict:
    # As /ws/voice when its socket closes: memory, map actions, draft and pending confirmation go with the call.
    await run_in_threadpool(pipeline.end_session, body.user_id, body.conversation_id, [body.conversation_id])
    logger.info("[VOICE] livekit session ended")
    return {"ok": True}
