"""What a plan allows. This is the only place plan limits are checked.

LIMITS_ENABLED=true turns blocking on; otherwise usage is recorded and nothing is blocked.
A counter starts at the later of the IST calendar month (MONTHLY features) and the start of the user's current
plan, so nothing carries over from an earlier plan. The public demo account is exempt (demo.py has its own limits).
"""

import os
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

import demo
from billing import service
from models_db import AuthUserModel
from payment_models import UsageEvent
from rate_limiter import check_ws_rate_limit_sync

IST = timezone(timedelta(hours=5, minutes=30))
CHAT_PER_MINUTE = 20


@dataclass
class Usage:
    used: int
    limit: int | None            # None = unlimited
    resets_at: datetime | None   # None = never resets


class PlanLimitError(Exception):
    def __init__(self, feature: str, limit: int | None, used: int, resets_at: datetime | None, plan_code: str,
                 upgrade_to: str | None, message: str):
        super().__init__(message)
        self.feature = feature
        self.limit = limit
        self.used = used
        self.resets_at = resets_at
        self.plan_code = plan_code
        self.upgrade_to = upgrade_to

    def payload(self) -> dict:
        return {"detail": str(self), "code": "PLAN_LIMIT", "feature": self.feature, "limit": self.limit,
                "used": self.used, "resets_at": self.resets_at.isoformat() if self.resets_at else None,
                "plan_code": self.plan_code, "upgrade_to": self.upgrade_to}


def limits_enabled() -> bool:
    return os.getenv("LIMITS_ENABLED", "").strip().lower() == "true"


# ---------------------------------------------------------------- reading

def _upgrade_to(db: Session, feature: str, limit: int | None) -> str | None:
    """The first public plan that gives more of this feature than `limit` (for a FLAG, limit is 0)."""
    for plan in service.list_plans(db):
        found = service.features_of(plan).get(feature)
        if not found or plan.billing_interval == "NONE":
            continue
        if found["kind"] == "FLAG":
            if found["enabled"]:
                return plan.code
        elif found["limit"] is None or (limit is not None and found["limit"] > limit):
            return plan.code
    return None


def _error(db: Session, status, feature: str, limit: int, used: int, resets_at=None) -> PlanLimitError:
    month = " this month" if resets_at else ""
    message = {
        "trips": f"You've used all {limit} trips in your {status.plan_name} plan{month}.",
        "trip_max_days": f"Your {status.plan_name} plan allows trips of up to {limit} days.",
        "chat_messages": f"You've used all {limit} chat messages in your {status.plan_name} plan{month}.",
        "place_details": "Place details are available on paid plans.",
    }.get(feature, "Your plan doesn't include this.")
    return PlanLimitError(feature, limit, used, resets_at, status.plan_code, _upgrade_to(db, feature, limit), message)


def _limit_of(feature: dict | None) -> int | None:
    """A missing or switched-off feature allows nothing."""
    if not feature or not feature["enabled"]:
        return 0
    return feature["limit"]


def _month_start() -> date:
    return datetime.now(IST).date().replace(day=1)


def _next_month() -> datetime:
    following = (_month_start() + timedelta(days=32)).replace(day=1)
    return datetime(following.year, following.month, 1, tzinfo=IST)


def _usage(db: Session, user_id: str, status, feature: str) -> Usage:
    found = status.features.get(feature)
    monthly = bool(found) and found["reset_period"] == "MONTHLY"
    query = db.query(func.coalesce(func.sum(UsageEvent.quantity), 0)).filter(
        UsageEvent.user_id == user_id, UsageEvent.feature_key == feature)
    if monthly:
        query = query.filter(UsageEvent.period_start == _month_start())
    if status.plan_started_at:
        query = query.filter(UsageEvent.occurred_at >= status.plan_started_at)
    return Usage(int(query.scalar()), _limit_of(found), _next_month() if monthly else None)


def _usage_all(db: Session, user_id: str, status) -> dict:
    """Every counter's usage in one query: totals per feature and month, then the monthly or lifetime one."""
    counters = {key: f for key, f in status.features.items() if f["kind"] == "COUNTER"}
    if not counters:
        return {}
    query = (db.query(UsageEvent.feature_key, UsageEvent.period_start, func.sum(UsageEvent.quantity))
             .filter(UsageEvent.user_id == user_id, UsageEvent.feature_key.in_(list(counters))))
    if status.plan_started_at:
        query = query.filter(UsageEvent.occurred_at >= status.plan_started_at)
    totals: dict = {}
    for feature, period, total in query.group_by(UsageEvent.feature_key, UsageEvent.period_start).all():
        totals.setdefault(feature, {})[period] = int(total or 0)
    month = _month_start()
    result = {}
    for key, found in counters.items():
        monthly = found["reset_period"] == "MONTHLY"
        by_month = totals.get(key, {})
        used = by_month.get(month, 0) if monthly else sum(by_month.values())
        result[key] = Usage(used, _limit_of(found), _next_month() if monthly else None)
    return result


def usage_summary(db: Session, user_id: str, status=None) -> dict:
    return _usage_all(db, user_id, status or service.get_status(db, user_id))


# ---------------------------------------------------------------- checks

def check_cap(db: Session, user_id: str, feature: str, value: int) -> None:
    """For a per-item maximum such as trip_max_days."""
    if not limits_enabled() or demo._is_demo_user(user_id):
        return
    status = service.get_status(db, user_id)
    limit = _limit_of(status.features.get(feature))
    if limit is not None and value > limit:
        raise _error(db, status, feature, limit, value)


def allows(db: Session, user_id: str | None, flag: str) -> bool:
    """For an on/off feature. user_id None is a guest, who gets what the free plan gets."""
    if not limits_enabled() or (user_id and demo._is_demo_user(user_id)):
        return True
    found = service.get_status(db, user_id or "").features.get(flag)
    return bool(found and found["enabled"])


def require(db: Session, user_id: str | None, flag: str) -> None:
    if not allows(db, user_id, flag):
        raise _error(db, service.get_status(db, user_id or ""), flag, 0, 0)


def _record(db: Session, user_id: str, feature: str, request_id: str, reference_type: str | None,
            reference_id: str | None) -> bool:
    """Insert the usage row unless this request id was already counted. True if it was inserted: one statement."""
    values = dict(user_id=user_id, feature_key=feature, request_id=request_id, reference_type=reference_type,
                  reference_id=reference_id, occurred_at=datetime.now(timezone.utc), period_start=_month_start())
    dialect = db.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    elif dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert
    else:                                              # no ON CONFLICT here: look first
        if db.query(UsageEvent.id).filter_by(user_id=user_id, feature_key=feature, request_id=request_id).first():
            return False
        db.add(UsageEvent(**values))
        db.flush()
        return True
    result = db.execute(insert(UsageEvent).values(**values)
                        .on_conflict_do_nothing(index_elements=["user_id", "feature_key", "request_id"]))
    return result.rowcount == 1


def consume(db: Session, user_id: str, feature: str, request_id: str, reference_type: str | None = None,
            reference_id: str | None = None) -> Usage | None:
    """Count one use, or raise PlanLimitError. Does not commit: the caller's commit keeps the count.
    None for the demo account, and also while limits are off: then nothing can be refused, so it is just
    one insert (no lock, no plan lookup, no count). With limits on, the row lock also stops two requests
    both taking the last slot, and it is released by the caller's commit."""
    if demo._is_demo_user(user_id):
        return None
    if not limits_enabled():
        _record(db, user_id, feature, request_id, reference_type, reference_id)
        return None
    db.query(AuthUserModel.id).filter(AuthUserModel.id == user_id).with_for_update().first()
    status = service.get_status(db, user_id)
    usage = _usage(db, user_id, status, feature)
    if usage.limit is not None and usage.used >= usage.limit:
        seen = db.query(UsageEvent.id).filter(UsageEvent.user_id == user_id, UsageEvent.feature_key == feature,
                                              UsageEvent.request_id == request_id).first()
        if seen:                                       # a replay of a request already counted
            return usage
        raise _error(db, status, feature, usage.limit, usage.used, usage.resets_at)
    if _record(db, user_id, feature, request_id, reference_type, reference_id):
        usage.used += 1
    return usage


def check_available(db: Session, user_id: str, feature: str, pending: int = 0) -> None:
    """Refuse (PlanLimitError) when used + pending would leave no room for one more; records nothing.
    Trips (PLAN.md T7): checked at submit with pending = the user's trips still being made, counted by record()
    only when the trip becomes READY. Same user-row lock as consume(), so two submits can't both take the last
    slot (the second sees the first's GENERATING trip as pending once it's committed)."""
    if demo._is_demo_user(user_id) or not limits_enabled():
        return
    db.query(AuthUserModel.id).filter(AuthUserModel.id == user_id).with_for_update().first()
    status = service.get_status(db, user_id)
    usage = _usage(db, user_id, status, feature)
    taken = usage.used + max(0, int(pending))          # trips being made are shown as used: they will be
    if usage.limit is not None and taken >= usage.limit:
        raise _error(db, status, feature, usage.limit, taken, usage.resets_at)


def uncounted(db: Session, user_id: str, feature: str, request_ids: list) -> int:
    """How many of these request ids have no usage row yet (trips being made: pending, PLAN.md T7)."""
    if not request_ids:
        return 0
    seen = {r[0] for r in db.query(UsageEvent.request_id).filter(
        UsageEvent.user_id == user_id, UsageEvent.feature_key == feature,
        UsageEvent.request_id.in_(list(request_ids))).all()}
    return sum(1 for r in request_ids if r not in seen)


def record(db: Session, user_id: str, feature: str, request_id: str, reference_type: str | None = None,
           reference_id: str | None = None) -> bool:
    """Count one use without refusing (the check already passed: check_available at submit). Idempotent per
    request_id; does not commit (the caller's commit keeps it). True if a row was added. Demo account: nothing."""
    if demo._is_demo_user(user_id):
        return False
    return _record(db, user_id, feature, request_id, reference_type, reference_id)


# ---------------------------------------------------------------- the chat message gate

def _check_chat_rate(user_id: str) -> None:
    from redis_client import redis_conn
    try:
        wait = check_ws_rate_limit_sync(redis_conn, "chat", user_id, CHAT_PER_MINUTE, 60)
    except Exception:
        raise HTTPException(status_code=503, detail="Service temporarily unavailable. Please try again shortly.")
    if wait is not None:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please slow down.",
                            headers={"Retry-After": str(wait)})


def chat_message_gate(db: Session, user_id: str) -> None:
    """Every typed chat message passes here once, before the AI, however it reached the server: 20 a minute,
    then the plan's message limit. Commits, so the message stays counted even if the AI call fails."""
    _check_chat_rate(user_id)
    try:
        consume(db, user_id, "chat_messages", uuid.uuid4().hex)
        db.commit()
    except Exception:
        db.rollback()                     # releases the row lock
        raise
