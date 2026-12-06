"""Complimentary plans and the grant script. Run from backend/: python -m tests.test_billing_complimentary"""
from datetime import timedelta

from tests.fake_billing_setup import activate, check, client, database, fake, finish, new_user, pm, rows, status

from billing import limits, service
from models_db import AuthUserModel
from scripts.grant_complimentary import grant, parse_date


def run(cutoff="2026-06-30", **kwargs):
    with database.SessionLocal() as db:
        return grant(db, parse_date(cutoff), **kwargs)


def post(path, headers, **body):
    return client.post(f"/api/billing/{path}", json=body or None, headers=headers)


old = new_user("old")
paid = new_user("paid")
activate(paid)
new_user("guest", status="GUEST", provider="GUEST")
late = new_user("late")
with database.SessionLocal() as db:
    db.get(AuthUserModel, "late").created_at = "2026-07-01T00:00:00Z"
    db.commit()

check("dry run counts and writes nothing", run(dry_run=True)[0] == 1 and rows("old") == [])
check("only the old unpaid user is granted", run()[0] == 1)
check("guest, late and paid users are left alone",
      rows("guest") == [] and rows("late") == [] and [r.gateway for r in rows("paid")] == ["RAZORPAY"])
check("re-running grants nothing", run()[0] == 0 and len(rows("old")) == 1)

mine = status(old)
check("status is a complimentary Pro plan", mine["plan_code"] == "PRO_MONTHLY" and mine["complimentary"]
      and mine["current_period_end"] is None)
check("paid plans are not complimentary", status(paid)["complimentary"] is False)
check("Pro limits apply", mine["usage"]["trips"]["limit"] == 10 and mine["usage"]["chat_messages"]["limit"] == 2500)
import os
os.environ["LIMITS_ENABLED"] = "true"          # with limits off, consume only records and returns nothing
with database.SessionLocal() as db:
    check("consume uses Pro limits", limits.consume(db, "old", "chat_messages", "m1").limit == 2500)
    db.rollback()
os.environ.pop("LIMITS_ENABLED")

before = len(fake.cancels)
for path, body in (("subscribe", {"plan_code": "STANDARD_MONTHLY"}),
                   ("change-plan", {"plan_code": "STANDARD_MONTHLY"}), ("cancel", {})):
    response = post(path, old, **body)
    check(f"{path} is 409", response.status_code == 409 and "never expires" in response.json()["detail"])
check("and Razorpay is not touched", len(fake.cancels) == before)

# time-limited grant
timed = new_user("timed")
run(until=service._now() + timedelta(days=30))
check("--until sets an end", status(timed)["complimentary"] and status(timed)["current_period_end"])
check("subscribe during it is 409", "runs until" in post("subscribe", timed, plan_code="PRO_MONTHLY").json()["detail"])
with database.SessionLocal() as db:
    db.query(pm.UserSubscription).filter_by(user_id="timed").update(
        {"current_period_end": service._now() - timedelta(days=1)})
    db.commit()
check("after the end the user is Free", status(timed)["status"] == "FREE")
check("and can be granted again", run()[0] == 1 and status(timed)["complimentary"])

finish()
