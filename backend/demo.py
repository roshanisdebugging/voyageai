"""
Demo mode for the Docker setup (docker-compose.yml at the repo root).

DEMO_MODE=true (compose default):
  - startup seeds, once, the demo account (DEMO_USER_EMAIL / DEMO_USER_PASSWORD, default test@gmail.com / test123,
    bcrypt-hashed like any account) with onboarding done and one READY sample trip (clearly made-up data, titled
    "Sample trip"). Running it again changes nothing.
  - POST /api/auth/demo-login opens a session for that account (the app skips the login screen); the route does
    not exist (404) when DEMO_MODE is off. The credentials live only here and in the backend env, never in the
    frontend bundle.
  - the demo account has strict daily limits (env, below); over a limit -> a plain Hinglish message.
Guard: demo mode refuses to run against a database that isn't the compose Postgres (host "postgres" or a local
host) unless ALLOW_DEMO_WITH_EXTERNAL_DB=true, so a Neon URL can never get a public demo account.
DEMO_MODE unset/false: none of this exists and login works exactly as before.
"""
from __future__ import annotations

import json
import os
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Optional
from urllib.parse import urlparse

LOCAL_DB_HOSTS = {"postgres", "localhost", "127.0.0.1", "::1", "db"}

_LIMIT_DEFAULTS = {"trips": 3, "itinerary": 5, "voice_seconds": 300}
_LIMIT_ENV = {"trips": "DEMO_TRIPS_PER_DAY", "itinerary": "DEMO_ITINERARY_CALLS_PER_DAY",
              "voice_seconds": "DEMO_VOICE_MINUTES_PER_DAY"}
LIMIT_MESSAGES = {
    "trips": "Demo ki aaj ki limit poori ho gayi: din mein {n} trip hi ban sakti hain. Kal phir try kijiye.",
    "itinerary": "Demo ki aaj ki limit poori ho gayi: din mein {n} itinerary hi ban sakti hain. Kal phir try kijiye.",
    "voice_seconds": "Demo ki aaj ki voice limit poori ho gayi ({n} minute). Kal phir try kijiye.",
}


class DemoGuardError(RuntimeError):
    """DEMO_MODE=true against an external database without ALLOW_DEMO_WITH_EXTERNAL_DB=true."""


class DemoLimitError(ValueError):
    """The demo account used up a daily limit. str(err) is the message to show."""


def _true(name: str) -> bool:
    return os.getenv(name, "").strip().lower() == "true"


def demo_mode() -> bool:
    return _true("DEMO_MODE")


def demo_email() -> str:
    return (os.getenv("DEMO_USER_EMAIL") or "test@gmail.com").strip().lower()


def _demo_password() -> str:
    return os.getenv("DEMO_USER_PASSWORD") or "test123"


def db_host(url: Optional[str]) -> str:
    try:
        return (urlparse(url or "").hostname or "").lower()
    except ValueError:
        return ""


def check_guard(database_url: Optional[str] = None) -> None:
    """Raises DemoGuardError when demo mode would run on an external database. No DB connection is made."""
    if not demo_mode():
        return
    url = database_url if database_url is not None else os.getenv("DATABASE_URL", "")
    host = db_host(url)
    if url.startswith("sqlite"):
        return
    if host in LOCAL_DB_HOSTS or _true("ALLOW_DEMO_WITH_EXTERNAL_DB"):
        return
    raise DemoGuardError(f"DEMO_MODE=true refused: DATABASE_URL points to an external host ({host or 'unknown'}). "
                         f"Use the compose Postgres, or set ALLOW_DEMO_WITH_EXTERNAL_DB=true on purpose.")


def demo_active() -> bool:
    """Demo mode on AND allowed for this database."""
    if not demo_mode():
        return False
    try:
        check_guard()
        return True
    except DemoGuardError:
        return False


# ---------------------------------------------------------------- the seed
def seed(db) -> str:
    """Creates the demo account and its sample trip if missing. Idempotent. Returns 'created' or 'exists'."""
    import auth
    from models_db import AuthUserModel, UserPreferencesModel, UserProfileModel
    from models_trip import TripModel

    check_guard()
    email = demo_email()
    user = db.query(AuthUserModel).filter(AuthUserModel.email == email).first()
    created = user is None
    now = datetime.now(timezone.utc).isoformat()
    if user is None:
        uid = f"usr_demo{uuid.uuid4().hex[:6]}"
        user = AuthUserModel(id=uid, provider="EMAIL", provider_user_id=email, email=email,
                             password_hash=auth.hash_password(_demo_password()), phone=None, email_verified=True,
                             phone_verified=True, status="ACTIVE", created_at=now, last_login_at=now)
        db.add(user)
        db.add(UserProfileModel(user_id=uid, first_name="Demo", last_name="User", avatar_url=None,
                                preferred_language="en", preferred_currency="INR", timezone="Asia/Kolkata",
                                onboarding_status="COMPLETED", onboarding_step="DONE", created_at=now, updated_at=now))
        db.add(UserPreferencesModel(user_id=uid, travel_styles_json=json.dumps(["culture", "food"]),
                                    transport_preferences_json=json.dumps([]), dietary_preferences_json=json.dumps([]),
                                    food_interests_json=json.dumps([]), activity_interests_json=json.dumps([]),
                                    budget_level="MODERATE", created_at=now, updated_at=now))
        db.commit()

    has_trip = db.query(TripModel).filter(TripModel.user_id == user.id).first() is not None
    if not has_trip:
        _seed_trip(db, user.id)
    return "created" if created else "exists"


def _seed_trip(db, user_id: str) -> None:
    """One READY sample trip, 3 days, starting in 10 days. Built by the mock planner (made-up sample data), never
    by a paid model call."""
    import itinerary_service
    from models_trip import TripModel

    start = date.today() + timedelta(days=10)
    now = datetime.now(timezone.utc).isoformat()
    tid = f"trip_demo{uuid.uuid4().hex[:8]}"
    db.add(TripModel(
        id=tid, user_id=user_id, title="Sample trip: Goa (demo)", status="PLANNING", itinerary_status="GENERATING",
        start_date=start.isoformat(), end_date=(start + timedelta(days=2)).isoformat(), total_days=3,
        destination_json=json.dumps({"name": "Goa", "country": "India", "latitude": 15.2993, "longitude": 74.124}),
        travelers_json=json.dumps([{"type": "ADULT"}, {"type": "ADULT"}]),
        preferences_snapshot_json=json.dumps({"travelStyles": ["relaxed"]}),
        budget_json=json.dumps({"level": "moderate", "targetAmount": 30000}), created_at=now, updated_at=now))
    db.commit()
    old_provider, old_cache = os.environ.get("AI_PROVIDER"), itinerary_service.get_cached_itinerary
    os.environ["AI_PROVIDER"] = "mock"                         # made-up sample plan, no model call
    itinerary_service.get_cached_itinerary = lambda key: None  # never a cached real plan
    try:
        import database
        itinerary_service.process_async_itinerary_generation(tid, database.SessionLocal)
    finally:
        itinerary_service.get_cached_itinerary = old_cache
        if old_provider is None:
            os.environ.pop("AI_PROVIDER", None)
        else:
            os.environ["AI_PROVIDER"] = old_provider


def demo_user_id(db) -> Optional[str]:
    from models_db import AuthUserModel
    user = db.query(AuthUserModel).filter(AuthUserModel.email == demo_email()).first()
    return user.id if user else None


# ---------------------------------------------------------------- daily limits (demo account only)
def limit(kind: str) -> int:
    raw = os.getenv(_LIMIT_ENV[kind], "")
    try:
        value = float(raw) if raw.strip() else None
    except ValueError:
        value = None
    if value is None or value < 0:
        value = _LIMIT_DEFAULTS[kind] / (60 if kind == "voice_seconds" else 1)
    return int(value * 60) if kind == "voice_seconds" else int(value)


def _is_demo_user(user_id: str) -> bool:
    if not demo_active() or not user_id:
        return False
    import database
    with database.SessionLocal() as db:
        return demo_user_id(db) == user_id


def _key(kind: str, user_id: str) -> str:
    return f"demo:limit:{kind}:{user_id}:{date.today().isoformat()}"


def _message(kind: str) -> str:
    n = limit(kind)
    return LIMIT_MESSAGES[kind].format(n=n // 60 if kind == "voice_seconds" else n)


def check(kind: str, user_id: str, add: int = 1, *, count: bool = True) -> None:
    """For the demo account: raises DemoLimitError when this would go over today's limit; else counts `add`
    (unless count=False). Anyone else: nothing. Redis down -> refused (fails closed) for the demo account."""
    if not _is_demo_user(user_id):
        return
    from redis_client import redis_conn
    cap = limit(kind)
    try:
        used = int(redis_conn.get(_key(kind, user_id)) or 0)
    except Exception:
        raise DemoLimitError("Demo abhi available nahi hai. Thodi der baad try kijiye.")
    if used >= cap or (count and kind != "voice_seconds" and used + add > cap):
        raise DemoLimitError(_message(kind))
    if count and add:
        pipe = redis_conn.pipeline()
        pipe.incrby(_key(kind, user_id), add)
        pipe.expire(_key(kind, user_id), 2 * 86_400)
        pipe.execute()


# ---------------------------------------------------------------- which keys are set
FEATURE_KEYS = {
    "ai": ("OPENAI_API_KEY",),                       # itineraries, chat, voice agent, voice STT
    "voice_stt": ("OPENAI_API_KEY",),
    "voice_tts": ("SARVAM_API_KEY",),
    "maps": ("GOOGLE_MAPS_SERVER_KEY", "GOOGLE_MAPS_API_KEY", "GOOGLE_MAP_DEMO_KEY"),
    "ai_fallback": ("GROQ_API_KEY", "GEMINI_API_KEY"),
    "email": ("SMTP_USER",),
}


def count(kind: str, user_id: str, add: int = 1) -> None:
    """Count `add` for the demo account without checking (the check ran earlier: a trip is checked at submit and
    counted when it becomes READY, PLAN.md T7). Anyone else, or Redis down: nothing."""
    if not _is_demo_user(user_id) or not add:
        return
    try:
        from redis_client import redis_conn
        pipe = redis_conn.pipeline()
        pipe.incrby(_key(kind, user_id), add)
        pipe.expire(_key(kind, user_id), 2 * 86_400)
        pipe.execute()
    except Exception:
        pass


def feature_status() -> dict:
    """{feature: True/False} by whether any of its key variables is set. Names only; never a value."""
    return {f: any(os.getenv(k, "").strip() for k in keys) for f, keys in FEATURE_KEYS.items()}


def key_status_line() -> str:
    missing = sorted({keys[0] for f, keys in FEATURE_KEYS.items() if not any(os.getenv(k, "").strip() for k in keys)})
    return "[KEYS] all set" if not missing else "[KEYS] not set: " + ", ".join(missing) + " (those features say 'key not set')"
