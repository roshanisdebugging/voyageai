"""Remembers what get_status reads from the database, so a request needs no query for it.

Two caches, both off when their TTL is 0 (the billing tests set it to 0 so every change shows at once):
- a user's subscription rows, in Redis, BILLING_STATUS_CACHE_SECONDS (default 5 minutes). Dates are stored with
  the rows, so "has this plan ended?" is still worked out on every read. Any commit that changes a
  subscription clears that user's copy (see the Session hooks below), and so does signing in or out
  (auth.create_session_record / revoke_session); a change made straight in SQL shows up at the next
  sign-in or when the copy expires.
- the free plan, in this process, BILLING_CATALOG_CACHE_SECONDS (default 60 seconds).
Redis being down never breaks a request: the caller just reads the database.
"""

import json
import os
import time
from datetime import datetime
from types import SimpleNamespace

from sqlalchemy import event
from sqlalchemy.orm import Session

ROWS_KEY = "billing:rows:{}"
RECENT_KEY = "billing:rows:changed:{}"      # set for a moment after a change, so a slow reader doesn't re-cache old rows
RECENT_SECONDS = 10
TOUCHED = "billing_touched_users"           # in Session.info: users whose subscriptions this session changed

_DATES = ("current_period_start", "current_period_end", "scheduled_start_at", "updated_at")
_ROW_FIELDS = ("id", "status", "gateway", "cancel_at_period_end", "end_reason", "last_failure_code",
               "last_failure_message")
_FEATURE_FIELDS = ("feature_key", "kind", "enabled", "limit_value", "reset_period")


def _seconds(name: str, default: int) -> int:
    try:
        return max(0, int(os.getenv(name, str(default))))
    except ValueError:
        return default


def rows_ttl() -> int:
    return _seconds("BILLING_STATUS_CACHE_SECONDS", 300)


def catalog_ttl() -> int:
    return _seconds("BILLING_CATALOG_CACHE_SECONDS", 60)


def _redis():
    from redis_client import redis_conn
    return redis_conn


# ---------------------------------------------------------------- subscription rows

def _plan_dict(plan) -> dict:
    return {"code": plan.code, "name": plan.name,
            "features": [{f: getattr(x, f) for f in _FEATURE_FIELDS} for x in plan.features]}


def _row_dict(row) -> dict:
    data = {f: getattr(row, f) for f in _ROW_FIELDS}
    data.update({f: (getattr(row, f).isoformat() if getattr(row, f) is not None else None) for f in _DATES})
    data["plan"] = _plan_dict(row.plan)
    return data


def _row_object(data: dict) -> SimpleNamespace:
    """Looks like a UserSubscription with its plan loaded, for the read side of get_status."""
    row = SimpleNamespace(**{f: data[f] for f in _ROW_FIELDS})
    for f in _DATES:
        setattr(row, f, datetime.fromisoformat(data[f]) if data[f] else None)
    plan = data["plan"]
    row.plan = SimpleNamespace(code=plan["code"], name=plan["name"],
                               features=[SimpleNamespace(**f) for f in plan["features"]])
    return row


def load_rows(user_id: str) -> list | None:
    """The cached rows, or None when there is no usable copy."""
    if not rows_ttl():
        return None
    try:
        raw = _redis().get(ROWS_KEY.format(user_id))
        return [_row_object(d) for d in json.loads(raw)] if raw else None
    except Exception:
        return None


def store_rows(user_id: str, rows: list) -> None:
    ttl = rows_ttl()
    if not ttl:
        return
    try:
        client = _redis()
        if client.exists(RECENT_KEY.format(user_id)):       # changed a moment ago: our rows may be older
            return
        client.setex(ROWS_KEY.format(user_id), ttl, json.dumps([_row_dict(r) for r in rows]))
    except Exception:
        pass


def forget(user_ids) -> None:
    ids = [u for u in user_ids if u]
    if not ids or not rows_ttl():
        return
    try:
        client = _redis()
        pipe = client.pipeline()
        for user_id in ids:
            pipe.delete(ROWS_KEY.format(user_id))
            pipe.setex(RECENT_KEY.format(user_id), RECENT_SECONDS, "1")
        pipe.execute()
    except Exception:
        pass


def forget_everyone() -> None:
    """After a bulk UPDATE or DELETE, where the affected users are not known."""
    if not rows_ttl():
        return
    try:
        client = _redis()
        for key in client.scan_iter("billing:rows:*", count=500):
            client.delete(key)
    except Exception:
        pass


def has_pending_changes(db: Session) -> bool:
    """True if this session holds subscription changes that are not committed yet: then it must read the database."""
    return bool(db.info.get(TOUCHED)) or any(type(o).__name__ == "UserSubscription" for o in (*db.new, *db.dirty))


# Clear a user's copy once a commit that changed their subscription has gone through.
def _remember_changes(session, flush_context) -> None:
    touched = session.info.setdefault(TOUCHED, set())
    for obj in (*session.new, *session.dirty, *session.deleted):
        if type(obj).__name__ == "UserSubscription" and getattr(obj, "user_id", None):
            touched.add(obj.user_id)


def _after_commit(session) -> None:
    forget(session.info.pop(TOUCHED, ()))


def _after_rollback(session, previous_transaction=None) -> None:
    session.info.pop(TOUCHED, None)


event.listen(Session, "after_flush", _remember_changes)
event.listen(Session, "after_commit", _after_commit)
event.listen(Session, "after_soft_rollback", _after_rollback)
event.listen(Session, "after_bulk_update", lambda ctx: forget_everyone() if ctx.mapper.class_.__name__ == "UserSubscription" else None)
event.listen(Session, "after_bulk_delete", lambda ctx: forget_everyone() if ctx.mapper.class_.__name__ == "UserSubscription" else None)


# ---------------------------------------------------------------- the free plan (in this process)

_free: tuple[float, SimpleNamespace] | None = None


def free_plan(load) -> SimpleNamespace:
    """The free plan as plain data. `load()` reads it from the database when the copy is missing or old."""
    global _free
    ttl = catalog_ttl()
    if ttl and _free and _free[0] > time.monotonic():
        return _free[1]
    plan = load()
    data = SimpleNamespace(code=plan.code, name=plan.name,
                           features=[SimpleNamespace(**{f: getattr(x, f) for f in _FEATURE_FIELDS}) for x in plan.features])
    if ttl:
        _free = (time.monotonic() + ttl, data)
    return data
