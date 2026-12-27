"""The checks every voice turn passes before the brain, shared by the HTTP voice routes (livekit_voice/brain_route.py):
the per-user rate limits (Redis, fails closed), the demo account's daily minutes, the open trip's ownership, and the
page's hints (device location, place on screen). Also the "voice" logger's handler.
"""
import logging
import time
from typing import Any, Optional, Tuple

from fastapi import HTTPException

from voice import messages as m, pipeline

logger = logging.getLogger("voice")

RATE_PER_MINUTE = 15
RATE_PER_DAY = 100


def install_voice_logging() -> None:
    """Gives the "voice" logger its handler. Idempotent."""
    if not logger.handlers:  # uvicorn doesn't configure app loggers; voice logs carry no words
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False


def _parse_location(raw: Any) -> Optional[Tuple[float, float]]:
    """The device's current position sent by the app with "start" ({lat, lng, accuracy_m}); India only, accuracy
    1 km or better (a missing accuracy counts as unusable), else ignored. Never logged."""
    if not isinstance(raw, dict):
        return None
    try:
        lat, lng = float(raw.get("lat")), float(raw.get("lng"))
        acc = float(raw.get("accuracy_m"))
    except (TypeError, ValueError):
        return None
    from places import in_india
    from voice.tools.lookups import LOCATION_MAX_ACCURACY_M
    if not (acc == acc and 0 <= acc <= LOCATION_MAX_ACCURACY_M):
        return None
    return (round(lat, 5), round(lng, 5)) if in_india(lat, lng) else None


ORIGIN_LOCATION_MAX_AGE_S = 10 * 60
_CLOCK_SKEW_S = 2 * 60


def _parse_origin_location(raw: Any) -> Optional[Tuple[float, float]]:
    """_parse_location, but only for a reading taken in the last 10 minutes ({..., at: epoch ms}): the only one whose
    city may be offered as the starting city. No "at" = unknown age = not used."""
    position = _parse_location(raw)
    if position is None:
        return None
    try:
        age_s = time.time() - float(raw.get("at")) / 1000
    except (TypeError, ValueError):
        return None
    return position if -_CLOCK_SKEW_S <= age_s <= ORIGIN_LOCATION_MAX_AGE_S else None


def _resolve_trip(trip_id: Optional[str], user_id: str) -> Optional[pipeline.TripInfo]:
    """The open trip for the agent, only if it is the user's own. Title, dates and its (checked) ID."""
    if not trip_id:
        return None
    import database
    from ownership import find_owned_trip
    try:
        with database.SessionLocal() as db:
            trip = find_owned_trip(db, str(trip_id)[:80], user_id)
            if not trip:
                return None
            return pipeline.TripInfo(title=(trip.title or "")[:120], start_date=trip.start_date, end_date=trip.end_date,
                                     id=trip.id)
    except Exception:
        return None


def _screen_place(raw, screen: Optional[str]) -> Optional[dict]:
    """Step 5: the place page on screen ({place_id, name, address}). Only on /details/<that place_id>; checked shape."""
    import re
    if not isinstance(raw, dict) or not screen or not screen.startswith("/details/"):
        return None
    place_id = str(raw.get("place_id") or "")
    name = str(raw.get("name") or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,300}", place_id) or not name or screen.split("?")[0] != f"/details/{place_id}":
        return None
    return {"place_id": place_id, "name": name[:120], "address": str(raw.get("address") or "")[:200]}


async def _check_rate_limits(user_id: str) -> Optional[str]:
    """None if allowed, else an error code."""
    from rate_limiter import check_ws_rate_limit
    try:
        await check_ws_rate_limit("voice", user_id, RATE_PER_MINUTE, 60)
        await check_ws_rate_limit("voice_day", user_id, RATE_PER_DAY, 86_400)
        return None
    except HTTPException as err:
        return m.ErrorCode.RATE_LIMITED if err.status_code == 429 else m.ErrorCode.UNAVAILABLE
    except Exception:
        return m.ErrorCode.UNAVAILABLE


def _demo_voice_message(user_id: str, add_seconds: int = 0) -> Optional[str]:
    """The public demo account's daily voice minutes (DEMO_MODE only): the message when used up, else None.
    add_seconds > 0 counts a finished recording."""
    import demo
    try:
        demo.check("voice_seconds", user_id, add=add_seconds, count=add_seconds > 0)
        return None
    except demo.DemoLimitError as err:
        return str(err)
    except Exception:
        return None
