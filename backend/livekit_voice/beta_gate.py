"""
Beta languages (voice/languages.py: beta=True) on LiveKit: while a yes / no question is open, an answer the code
does not recognise is ASKED AGAIN here, never acted on and never handed to the model as if it were a yes. A beta
language's word lists are new and unchecked by a native speaker, so a missed word must cost one more question, not a
wrong booking or a wrong trip.

Used by brain_route.py only: /ws/voice and the hi / en / bn turns never come through here. Reads the same open-question
state as roman_bn (a trip card / "show on the map?" question, a booking yes / no question). A recognised yes, no or
cancel passes through untouched. Logs nothing: these are the user's words.
"""
import logging

from livekit_voice import roman_bn

logger = logging.getLogger("voice")


def needs_reask(redis_conn, user_id: str, conversation_id: str, text: str, trip) -> bool:
    """True when a yes / no question is open and `text` is not a yes, no or cancel the code reads. Blocking (Redis).
    Never raises: on an error the turn goes on as before."""
    try:
        from voice import booking_voice as BV
        asked, booking, _edit, _free = roman_bn._question_open(redis_conn, user_id, conversation_id, trip)
        if booking:
            return BV.yes_no(text) is None and not BV.is_cancel(text)
        if asked:
            return not (roman_bn._clear(text) or BV.is_cancel(text))
        return False
    except Exception as err:
        logger.warning("[VOICE] livekit beta_gate skipped: %s", type(err).__name__)
        return False
