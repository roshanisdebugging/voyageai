"""What two or more routers share: the session user, token and cookie helpers, rate limiters, metrics, log helpers,
trip ownership. Nothing here imports main.py or a router."""

from fastapi import HTTPException, Header, Depends, Response, Request
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session
import json
import os
import uuid
from prometheus_client import Counter as _PromCounter, Gauge as _PromGauge

from database import get_db
from models import AuthUser
from models_trip import TripModel
import auth
from ownership import require_owned_trip
from rate_limiter import NetworkRateLimiter, UserRateLimiter


def raise_if_trip_failed(trip_id: Optional[str], user_id: str) -> None:
    """A new trip whose generation failed was deleted (PLAN.md T7). For an hour its id answers 410 with the
    reason, so a page that missed the WS event shows the same error instead of a plain "not found"."""
    if not trip_id or trip_id == "active_trip":
        return
    import itinerary_service
    for candidate in (trip_id, f"trip_{trip_id}"):
        failed = itinerary_service.failed_marker(candidate, user_id)
        if failed:
            raise HTTPException(status_code=410, detail=failed["message"], headers={"X-Trip-Failure": failed["reason"]})


TRIPS_CREATED_TOTAL = _PromCounter("trips_created_total", "Total trips created")
ONBOARDING_COMPLETED_TOTAL = _PromCounter("onboarding_completed_total", "Onboarding flows completed")
AI_CALLS_TOTAL = _PromCounter("ai_calls_total", "AI/LLM calls made", ["provider"])
DB_POOL_SIZE = _PromGauge("db_pool_size", "SQLAlchemy pool size")
DB_POOL_CHECKED_OUT = _PromGauge("db_pool_checked_out", "SQLAlchemy checked-out connections")
DB_POOL_OVERFLOW = _PromGauge("db_pool_overflow", "SQLAlchemy pool overflow")

SWAP_HOURS_DOWN = "We can't check opening hours right now, so this can't be swapped. Please try again in a minute."

# Production Rate Limiters: Network (Auth/Public) & User (Heavy Compute/Paid/Session)
# Login and paid AI limiters fail closed: if Redis is down they reject instead of letting everything through.
auth_login_limiter = NetworkRateLimiter(requests=5, window_seconds=60, key_prefix="rl:auth:login", fail_closed=True)
auth_register_limiter = NetworkRateLimiter(requests=5, window_seconds=60, key_prefix="rl:auth:register", fail_closed=True)
ai_trip_limiter = UserRateLimiter(requests=10, window_seconds=60, key_prefix="rl:ai:trip", fail_closed=True)
tts_limiter = UserRateLimiter(requests=15, window_seconds=60, key_prefix="rl:ai:tts", fail_closed=True)
places_limiter = UserRateLimiter(requests=60, window_seconds=60, key_prefix="rl:places", allow_guest=True)

# Place photos through our proxy (each one is a paid Google Place Photo call; the browser caches them for 1 h).
place_photo_limiter = UserRateLimiter(requests=120, window_seconds=60, key_prefix="rl:places:photo", allow_guest=True)

# Google Routes (paid; the demo key pauses at its daily limit): login required, fails closed.
routes_limiter = UserRateLimiter(requests=20, window_seconds=60, key_prefix="rl:routes", fail_closed=True)
osm_limiter = places_limiter
general_limiter = UserRateLimiter(requests=120, window_seconds=60, key_prefix="rl:general", allow_guest=True)

# Backward-compatibility alias
ai_limiter = ai_trip_limiter

COOKIE_NAME = "voyageai_session"
GUEST_COOKIE_NAME = "guest_session_id"
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"


def cookie_flags(request: Optional[Request]) -> tuple:
    """(secure, samesite) for auth cookies: Secure + SameSite=None over HTTPS, Lax over plain HTTP."""
    if request is None:
        return True, "none"
    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto", "").startswith("https")
    return (True, "none") if is_https else (False, "lax")


def log_event(msg: str):
    pass


def print_json_pretty(data: Any) -> str:
    try:
        if hasattr(data, "dict"):
            return json.dumps(data.dict(), indent=2, default=str)
        elif hasattr(data, "model_dump"):
            return json.dumps(data.model_dump(), indent=2, default=str)
        elif isinstance(data, (dict, list)):
            return json.dumps(data, indent=2, default=str)
        elif isinstance(data, str):
            try:
                parsed = json.loads(data)
                return json.dumps(parsed, indent=2, default=str)
            except Exception:
                return data
        return str(data)
    except Exception:
        return str(data)


def log_frontend_payload(endpoint: str, payload: Any, user_email: Optional[str] = None, usage_summary: Optional[Dict[str, str]] = None):
    """
    Formatted terminal output printer for all incoming data received from the frontend.
    """
    print("\n" + "=" * 80, flush=True)
    print(f"[FRONTEND DATA RECEIVED] -> Endpoint: {endpoint}", flush=True)
    if user_email:
        print(f"[USER] User: {user_email}", flush=True)
    print("-" * 80, flush=True)
    print("[PAYLOAD] Payload Data Received From Frontend:", flush=True)
    try:
        print(print_json_pretty(payload), flush=True)
    except Exception:
        print(str(payload), flush=True)
    
    if usage_summary:
        print("-" * 80, flush=True)
        print("[FIELD USAGE] Field Usage & Explanation in Backend:", flush=True)
        for key, explanation in usage_summary.items():
            print(f"   * {key}: {explanation}", flush=True)
    print("=" * 80 + "\n", flush=True)


def extract_token_optional(request: Request, authorization: Optional[str] = Header(None)) -> Optional[str]:
    # 1. HttpOnly session cookie
    token = request.cookies.get(COOKIE_NAME)
    # 2. Authorization header (Bearer ...) or X-Auth-Token header
    if not token:
        auth_hdr = authorization or request.headers.get("authorization") or request.headers.get("x-auth-token")
        if auth_hdr:
            auth_hdr = auth_hdr.strip()
            if auth_hdr.lower().startswith("bearer "):
                token = auth_hdr[7:].strip()
            else:
                token = auth_hdr
    return token


def extract_token(request: Request, authorization: Optional[str] = Header(None)) -> str:
    token = extract_token_optional(request, authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication token missing")
    return token


def get_current_user(
    request: Request,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> AuthUser:
    cached_user = getattr(request.state, "user", None)
    if isinstance(cached_user, AuthUser):
        return cached_user
    token = extract_token(request, authorization)
    try:
        auth_user, _, _ = auth.get_session_user(db, token)
        request.state.user = auth_user
        return auth_user
    except Exception as err:
        log_event(f"❌ Session user lookup failed: {str(err)}")
        raise HTTPException(status_code=401, detail="Invalid or expired session")


def get_current_user_profile(
    request: Request,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    token = extract_token(request, authorization)
    try:
        return auth.get_session_user(db, token)
    except Exception as err:
        log_event(f"❌ Session user lookup failed: {str(err)}")
        raise HTTPException(status_code=401, detail="Invalid or expired session")


def get_current_user_or_guest(
    request: Request,
    response: Response,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Extracts authenticated user session token from HttpOnly cookie or Authorization header.
    If no valid auth token is present, resolves or creates a unique guest_session_id cookie (guest_<uuid>).
    Returns (AuthUser, UserProfile, UserPreferences, is_authenticated: bool).
    """
    token = extract_token_optional(request, authorization)
    if token:
        try:
            auth_user, user_profile, user_prefs = auth.get_session_user(db, token)
            return auth_user, user_profile, user_prefs, True
        except Exception:
            pass

    guest_id = request.cookies.get(GUEST_COOKIE_NAME)
    if not guest_id or not str(guest_id).startswith("guest_"):
        guest_id = f"guest_{uuid.uuid4().hex[:10]}"

    is_secure, samesite = cookie_flags(request)

    try:
        response.set_cookie(
            key=GUEST_COOKIE_NAME,
            value=guest_id,
            httponly=True,
            secure=is_secure,
            samesite=samesite,
            max_age=365 * 86400,
            path="/"
        )
    except Exception:
        pass

    from models import AuthUser
    guest_auth_user = AuthUser(
        id=guest_id,
        provider="GUEST",
        providerUserId=guest_id,
        email=None,
        phone=None,
        emailVerified=False,
        phoneVerified=False,
        status="GUEST",
        createdAt=auth.get_current_iso_time(),
        lastLoginAt=auth.get_current_iso_time()
    )

    return guest_auth_user, None, None, False


def get_user_or_guest(
    request: Request,
    response: Response,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> AuthUser:
    """Dependency returning authenticated AuthUser if session token valid, or guest AuthUser without throwing 401."""
    auth_user, _, _, _ = get_current_user_or_guest(request, response, authorization, db)
    return auth_user


def get_current_user_optional(
    request: Request,
    response: Response,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    auth_user, user_profile, user_prefs, _ = get_current_user_or_guest(request, response, authorization, db)
    return auth_user, user_profile, user_prefs


def verify_trip_ownership(trip_id: str, user_id: str, db: Session) -> TripModel:
    return require_owned_trip(db, trip_id, user_id)


# In-memory location history store (per user)
_user_location_history: dict = {}


def resolve_ws_session(db: Session, token: Optional[str]):
    """Returns (AuthUser, UserProfile, UserPreferences) for a valid token, else None."""
    if not token:
        return None
    try:
        return auth.get_session_user(db, token)
    except Exception:
        return None


SWAP_OPTIONS_SHOWN = 3
SWAP_CANDIDATES_TO_MODEL = 15


def trip_taken_places(db: Session, trip) -> Tuple[set, set]:
    """(place_ids, normalised titles) of every activity in the trip: a swap never offers one of them."""
    from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
    rows = (db.query(ItineraryActivityModel.place_id, ItineraryActivityModel.title, ItineraryActivityModel.location_name)
            .join(ItineraryDayModel, ItineraryDayModel.id == ItineraryActivityModel.day_id)
            .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id)
            .filter(ItineraryModel.trip_id == trip.id).all())
    ids = {r[0] for r in rows if r[0]}
    names = {" ".join(str(t).lower().split()) for r in rows for t in (r[1], r[2]) if t}
    return ids, names


def open_swap_options(db: Session, activity, trip, *, pick_fn=None) -> Dict[str, Any]:
    """Swap choices for one activity (PLAN.md T4): only Google places open at its date and slot, same kind, not in
    the trip. The model only picks up to 3 of them (by ref) and writes the tag / cost / line; if it is down or picks
    badly, the best rated fill the rest. Nothing invented. Raises open_places.PlacesUnavailable."""
    import open_places
    from models_itinerary import ItineraryDayModel
    day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == activity.day_id).first()
    date = day.date if day else None
    taken_ids, taken_names = trip_taken_places(db, trip)
    found = [p for p in open_places.swap_options(trip, activity, date, taken_ids)
             if " ".join(p.name.lower().split()) not in taken_names]
    if not found:
        return {"alternatives": [], "empty": True, "message": "Nothing else is open at this time."}
    candidates = found[:SWAP_CANDIDATES_TO_MODEL]
    by_ref = {p.ref: p for p in candidates}
    dest_name, _ = open_places.destination_parts(trip.destination)
    picks: List[Dict[str, Any]] = []
    try:
        if pick_fn is not None:
            raw = pick_fn(activity, candidates, date)
        else:
            from ai_provider import complete_json
            lines = "\n".join(f"{p.ref} | {p.name} | {p.rating or '-'} | open {open_places.hours_text(p, date)}"
                              for p in candidates)
            prompt = (f"A traveler in {dest_name} wants to swap \"{activity.title}\" ({activity.activity_type}, "
                      f"{activity.time_slot}, about INR {activity.estimated_cost_inr or 0}). Every place below is open "
                      f"then. Pick the {SWAP_OPTIONS_SHOWN} best alternatives ONLY from this list, by ref:\n{lines}\n"
                      'Return JSON: {"picks": [{"ref": "P...", "tag": "Must Visit | Cultural | Hidden Gem", '
                      '"duration": "2 hours", "cost": 400, "description": "1 crisp sentence why."}]}')
            raw = json.loads(complete_json(prompt, temperature=0.3, timeout=12))
        for item in (raw or {}).get("picks") or []:
            if isinstance(item, dict) and item.get("ref") in by_ref and all(x["ref"] != item["ref"] for x in picks):
                picks.append(item)
    except Exception as e:
        print(f"[SWAP OPTIONS AI WARN] {type(e).__name__}", flush=True)
    for p in candidates:                              # the model down or short: the best rated fill the rest
        if len(picks) >= SWAP_OPTIONS_SHOWN:
            break
        if all(x["ref"] != p.ref for x in picks):
            picks.append({"ref": p.ref})
    out = []
    for item in picks[:SWAP_OPTIONS_SHOWN]:
        p = by_ref[item["ref"]]
        try:
            cost = max(0, int(float(item.get("cost"))))
        except (TypeError, ValueError):
            cost = None
        out.append({"id": p.ref, "placeRef": p.ref, "placeId": p.place_id, "title": p.name,
                    "category": "Food" if p.kind == "food" else "Sights",
                    "activityType": activity.activity_type, "tag": str(item.get("tag") or "Open then")[:40],
                    "duration": str(item.get("duration") or "")[:30], "cost": cost, "location": p.name,
                    "latitude": p.lat, "longitude": p.lng, "rating": p.rating,
                    "hours": open_places.hours_text(p, date),
                    "description": str(item.get("description") or f"Open {open_places.hours_text(p, date)}.")[:300]})
    return {"alternatives": out, "empty": False}
