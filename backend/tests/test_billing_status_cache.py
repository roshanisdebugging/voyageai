"""The status cache: no query for the rows on a repeat read, cleared by any commit that changes a subscription,
and a plan that has ended is Free on read even from the cache. Needs Redis.
Run from backend/: python -m tests.test_billing_status_cache"""
import os
from datetime import timedelta

from tests.fake_billing_setup import activate, check, client, database, deliver, finish, new_user, pm, status

from billing import service, status_cache
from redis_client import redis_conn

try:
    redis_conn.ping()
except Exception:
    print("SKIP no Redis")
    finish()

os.environ.pop("BILLING_STATUS_CACHE_SECONDS", None)      # the default (5 minutes)
os.environ["BILLING_CATALOG_CACHE_SECONDS"] = "60"
users = ["cache_a", "cache_b", "cache_c"]


def wipe():
    for user in users:
        redis_conn.delete(status_cache.ROWS_KEY.format(user), status_cache.RECENT_KEY.format(user))


def settle(user):          # a change leaves a short "changed a moment ago" mark; drop it so the next read may cache
    redis_conn.delete(status_cache.RECENT_KEY.format(user))


def statements(call):
    from sqlalchemy import event
    seen = []
    hook = lambda conn, cursor, statement, *rest: seen.append(statement)
    event.listen(database.engine, "before_cursor_execute", hook)
    try:
        call()
    finally:
        event.remove(database.engine, "before_cursor_execute", hook)
    return len(seen)


wipe()
a, b = new_user("cache_a"), new_user("cache_b")
activate(a)
settle("cache_a")

first = statements(lambda: status(a))
settle("cache_a")
second = statements(lambda: status(a))
check("first read: rows from the database", first >= 2)
check("repeat read: only the usage query is left", second == 1)
check("the answer is the same", status(a)["plan_code"] == "STANDARD_MONTHLY" and status(a)["status"] == "ACTIVE")
check("the copy is in Redis", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 1)
check("and keeps its 5 minutes", 240 < redis_conn.ttl(status_cache.ROWS_KEY.format("cache_a")) <= 300)

# a change through the app clears it
client.post("/api/billing/cancel", headers=a)
check("a cancel clears the copy at once", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 0)
check("and the next read shows it", status(a)["cancel_at_period_end"] is True)

# a plan that has ended is Free on read, from the copy, with no write
settle("cache_a")
status(a)
check("it is cached again", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 1)
real_now = service._now
service._now = lambda: real_now() + timedelta(days=60)
try:
    ended = status(a)
finally:
    service._now = real_now
check("after its end date the plan is Free, from the copy", ended["status"] == "FREE" and ended["plan_code"] == "FREE_TRIAL")

# a user with no plan is cached too (an empty list), and a bulk change clears every copy
status(b)
settle("cache_b")
status(b)
check("a free user is cached", redis_conn.exists(status_cache.ROWS_KEY.format("cache_b")) == 1)
with database.SessionLocal() as db:
    db.query(pm.UserSubscription).filter_by(user_id="cache_a").update({"cancel_at_period_end": False})
    db.commit()
check("a bulk update clears every copy", redis_conn.exists(status_cache.ROWS_KEY.format("cache_b")) == 0)

# a change that is not committed yet is read from the database
settle("cache_a")
status(a)
settle("cache_a")
with database.SessionLocal() as db:
    row = db.query(pm.UserSubscription).filter_by(user_id="cache_a").first()
    row.cancel_at_period_end = True
    check("uncommitted changes bypass the copy", service.get_status(db, "cache_a").cancel_at_period_end is True)
    db.rollback()
check("a rolled-back change leaves the copy alone", status(a)["cancel_at_period_end"] is False)

# a slow reader must not put old rows back after a change
settle("cache_a")
wipe()
status_cache.forget(["cache_a"])                 # a change just happened (the mark is set)
status(a)
check("right after a change nothing is cached", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 0)

# Redis failing never breaks a request
real = status_cache._redis
status_cache._redis = lambda: (_ for _ in ()).throw(RuntimeError("redis down"))
try:
    check("Redis down: status still answers from the database", status(a)["plan_code"] == "STANDARD_MONTHLY")
finally:
    status_cache._redis = real

# signing in or out clears the user's copy
import auth  # noqa: E402

settle("cache_a")
status(a)
check("cached before sign-in", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 1)
with database.SessionLocal() as db:
    token, _ = auth.create_session_record(db, "cache_a")
    db.commit()
check("sign-in clears the copy", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 0)

settle("cache_a")
status(a)
check("cached again", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 1)
settle("cache_b")
status(b)
with database.SessionLocal() as db:
    auth.revoke_session(db, token)
check("sign-out clears the copy", redis_conn.exists(status_cache.ROWS_KEY.format("cache_a")) == 0)

settle("cache_b")
status(b)
with database.SessionLocal() as db:
    auth.revoke_session(db, "token_does_not_exist")
check("an unknown token is harmless and leaves others alone", redis_conn.exists(status_cache.ROWS_KEY.format("cache_b")) == 1)

# the plan list is kept in the process
os.environ["BILLING_CATALOG_CACHE_SECONDS"] = "60"
client.get("/api/billing/plans")
check("the plan list repeat costs no query", statements(lambda: client.get("/api/billing/plans")) == 0)

wipe()
finish()
