"""Billing on a real Postgres: tables, seed, partial unique indexes, rollback SQL.

Needs an EMPTY throwaway database (the rollback drops the billing tables):
  BILLING_PG_URL=postgresql://user:pass@localhost:5432/billing_test python -m tests.test_billing_pg
"""
import os
import sys
from pathlib import Path

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
url = os.getenv("BILLING_PG_URL")
if not url:
    print("SKIP: set BILLING_PG_URL to an empty throwaway database")
    sys.exit(0)
os.environ["DATABASE_URL"] = url
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import inspect, text  # noqa: E402
from sqlalchemy.exc import IntegrityError  # noqa: E402

import database  # noqa: E402
import payment_models as pm  # noqa: E402
from models_db import AuthUserModel  # noqa: E402

TABLES = {"subscription_plans", "plan_features", "user_subscriptions", "usage_events", "payments",
          "webhook_events"}
if TABLES & set(inspect(database.engine).get_table_names()):
    print("REFUSED: this database already has billing tables")
    sys.exit(1)

failed = 0


def check(name, cond):
    global failed
    print(("PASS " if cond else "FAIL ") + name)
    failed += not cond


database.init_db()
check("tables created", TABLES <= set(inspect(database.engine).get_table_names()))
with database.SessionLocal() as db:
    check("four plans seeded", db.query(pm.SubscriptionPlan).count() == 4)
    plan_id = db.query(pm.SubscriptionPlan.id).first()[0]
    db.add(AuthUserModel(id="billing_pg_user", provider="EMAIL", provider_user_id="billing_pg_user",
                         created_at="2026-01-01T00:00:00Z", last_login_at="2026-01-01T00:00:00Z"))
    db.commit()
    for first, second, allowed in (("ACTIVE", "SCHEDULED", True), (None, "PENDING", False),
                                   (None, "SCHEDULED", False)):
        if first:
            db.add(pm.UserSubscription(user_id="billing_pg_user", plan_id=plan_id, status=first))
            db.commit()
        db.add(pm.UserSubscription(user_id="billing_pg_user", plan_id=plan_id, status=second))
        try:
            db.commit()
            ok = True
        except IntegrityError:
            db.rollback()
            ok = False
        check(f"{second} row allowed={allowed}", ok == allowed)

# Two requests for the last free trip at once: the row lock lets exactly one through.
os.environ["LIMITS_ENABLED"] = "true"
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

from billing import limits  # noqa: E402

with database.SessionLocal() as db:
    db.query(pm.UserSubscription).filter_by(user_id="billing_pg_user").delete()
    db.commit()
    for i in range(4):
        limits.consume(db, "billing_pg_user", "trips", f"used-{i}")
        db.commit()


def take_last(request_id):
    with database.SessionLocal() as db:
        try:
            limits.consume(db, "billing_pg_user", "trips", request_id)
            db.commit()
            return True
        except limits.PlanLimitError:
            return False


with ThreadPoolExecutor(2) as pool:
    check("parallel consume: exactly one gets the last slot", sorted(pool.map(take_last, ["a", "b"])) == [False, True])

sql = (BACKEND_DIR.parent / "docs" / "subscriptions.sql").read_text(encoding="utf-8")
with database.engine.begin() as conn:
    for line in sql.splitlines():
        if line.startswith("-- DROP TABLE"):
            conn.execute(text(line[3:]))
    conn.execute(text("DELETE FROM auth_users WHERE id = 'billing_pg_user'"))
check("rollback drops the tables", not TABLES & set(inspect(database.engine).get_table_names()))
print(f"\n{failed} failed")
sys.exit(1 if failed else 0)
