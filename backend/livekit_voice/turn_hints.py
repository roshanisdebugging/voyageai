"""
Backend side of two LiveKit fixes, used by brain_route.py only and only while VOICE_SAVE_MY_DAY is on.

Short yes / no: after a turn that left a yes / no question open the agent also sends very short sounds ("haan" can be
0.3 s). Such a sound counts only if the question is still open and the words are an answer.

Language lock: a short utterance's STT tag ("Ha, apply karo" heard as gu-IN) does not change the conversation's
language. Redis voice:lang:{user}:{conversation}, 30 minutes.

Never logs the user's words.
"""
import logging
from typing import Optional, Tuple

from voice.text_utils import words as tu_words

logger = logging.getLogger("voice")

TTL_SECONDS = 30 * 60
SHORT_WORDS = 3
SHORT_AUDIO_MS = 1500
TEMPLATE_CODES = ("hi", "en", "bn")     # a template language the brain can use without installing a pack
# script block -> the STT tags written in it (the first is used when the text switches to that script)
SCRIPTS = (
    (0x0900, 0x097F, ("hi-IN", "mr-IN")), (0x0980, 0x09FF, ("bn-IN",)), (0x0A00, 0x0A7F, ("pa-IN",)),
    (0x0A80, 0x0AFF, ("gu-IN",)), (0x0B00, 0x0B7F, ("od-IN",)), (0x0B80, 0x0BFF, ("ta-IN",)),
    (0x0C00, 0x0C7F, ("te-IN",)), (0x0C80, 0x0CFF, ("kn-IN",)), (0x0D00, 0x0D7F, ("ml-IN",)),
)


def expects_yes_no(redis_conn, user_id: str, conversation_id: str, trip) -> bool:
    """A question is open that a yes / no (or "trip" / "nearby") answers. Never raises."""
    try:
        from livekit_voice import roman_bn
        from voice import draft as D, nearby_choice as NC
        asked, booking, _edit, _free = roman_bn._question_open(redis_conn, user_id, conversation_id, trip)
        if asked or booking:
            return True
        draft = D.load(redis_conn, user_id, conversation_id)
        if draft is not None and draft.awaiting == "origin_suggest":
            return True
        state = NC.load(redis_conn, user_id, conversation_id)
        return state is not None and state["stage"] == NC.AWAITING_CHOICE
    except Exception as err:
        logger.warning("[VOICE] livekit expects_yes_no skipped: %s", type(err).__name__)
        return False


def is_answer(text: str) -> bool:
    """The transcript of a very short sound holds a yes / no / cancel word (or the trip-or-nearby choice)."""
    from voice import agent, booking_voice as BV, confirm_words as CW, nearby_choice as NC
    ws = tu_words(text)
    if not ws or len(ws) > 4:
        return False
    known = agent._YES_CORE | agent._NO_CORE | CW._POSITIVE | CW._NEGATIVE | NC._TRIP | NC._NEARBY
    return bool(set(ws) & known) or BV.is_cancel(text)


def _script_tags(text: str) -> Optional[Tuple[str, ...]]:
    counts = {}
    for ch in text or "":
        code = ord(ch)
        for low, high, tags in SCRIPTS:
            if low <= code <= high and ch.isalpha():
                counts[tags] = counts.get(tags, 0) + 1
    return max(counts, key=counts.get) if counts else None


def _key(user_id: str, conversation_id: str) -> str:
    return f"voice:lang:{user_id}:{conversation_id}"


def lock_language(redis_conn, user_id: str, conversation_id: str, tag: Optional[str], text: str,
                  audio_ms: int) -> Tuple[Optional[str], Optional[str]]:
    """(the STT tag this turn goes on with, a template language to hold the reply in or None). Never raises."""
    try:
        raw = redis_conn.get(_key(user_id, conversation_id))
        kept = (raw.decode("utf-8") if isinstance(raw, bytes) else raw) or None
        short = len(tu_words(text)) <= SHORT_WORDS or 0 < audio_ms < SHORT_AUDIO_MS
        script = _script_tags(text)
        if script is not None:                                   # written in another script: clearly that language
            new = kept if kept in script else (tag if tag in script else script[0])
        elif short and kept:
            if tag and tag != kept:
                logger.info("[VOICE] livekit language switch suppressed: heard=%s kept=%s audio_ms=%s", tag, kept, audio_ms)
            code = kept.split("-")[0].lower()
            redis_conn.setex(_key(user_id, conversation_id), TTL_SECONDS, kept)
            return kept, code if code in TEMPLATE_CODES else None
        elif short:
            return tag, None                                     # nothing to hold on to, and too little to set it
        else:
            new = tag or kept
        if new:
            redis_conn.setex(_key(user_id, conversation_id), TTL_SECONDS, new)
        return new, None
    except Exception as err:
        logger.warning("[VOICE] livekit language lock skipped: %s", type(err).__name__)
        return tag, None
