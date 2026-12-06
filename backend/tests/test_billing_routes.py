"""/api/billing/*. Run from backend/: python -m tests.test_billing_routes"""
import os

from tests.fake_billing_setup import (activate, check, client, database, deliver, fake, finish, new_user, pm, rows,
                                   sign, status, subscribe)


def post(path, headers, **body):
    return client.post(f"/api/billing/{path}", json=body or None, headers=headers)


def sub(headers, plan):
    return post("subscribe", headers, plan_code=plan)


# plans and status
plans = client.get("/api/billing/plans").json()
check("plans are public and ordered", [p["code"] for p in plans]
      == ["FREE_TRIAL", "STANDARD_MONTHLY", "STANDARD_ANNUAL", "PRO_MONTHLY"])
with database.SessionLocal() as db:
    db.query(pm.SubscriptionPlan).filter_by(code="PRO_MONTHLY").update({"is_active": False})
    db.commit()
check("inactive plans are hidden", len(client.get("/api/billing/plans").json()) == 3)
with database.SessionLocal() as db:
    db.query(pm.SubscriptionPlan).filter_by(code="PRO_MONTHLY").update({"is_active": True})
    db.commit()
asha = new_user("asha")
check("new user is on the free trial", status(asha)["plan_code"] == "FREE_TRIAL")
check("status needs a session", client.get("/api/billing/status").status_code == 401)

# subscribe
first = subscribe(asha)
check("subscribe makes a PENDING row", [r.status for r in rows("asha")] == ["PENDING"])
check("monthly total_count and notes", fake.subs[first]["total_count"] == 120
      and fake.subs[first]["notes"]["user_id"] == "asha")
check("same plan reuses the row", subscribe(asha) == first and len(rows("asha")) == 1)
annual = subscribe(asha, "STANDARD_ANNUAL")
check("another plan replaces it", [r.status for r in rows("asha")] == ["EXPIRED", "PENDING"]
      and (first, False) in fake.cancels and fake.subs[annual]["total_count"] == 10)
check("guest gets 403", sub(new_user("g", status="GUEST", provider="GUEST"), "STANDARD_MONTHLY").status_code == 403)
bo = new_user("bo")
check("unknown plan 404", sub(bo, "NOPE").status_code == 404)
check("free plan 400", sub(bo, "FREE_TRIAL").status_code == 400)
fake.fail = "boom"
response = sub(bo, "STANDARD_MONTHLY")
check("Razorpay failure is 502 with its reason", response.status_code == 502 and "boom" in response.json()["detail"])
check("and leaves no row", rows("bo") == [])
fake.fail = None
os.environ["BILLING_ENABLED"] = "false"
check("disabled billing is 503", sub(bo, "STANDARD_MONTHLY").status_code == 503)
check("status still works when disabled", status(bo)["status"] == "FREE")
os.environ["BILLING_ENABLED"] = "true"

# verify
cy = new_user("cy")
cy_sub = subscribe(cy)
body = {"razorpay_payment_id": "pay_1", "razorpay_subscription_id": cy_sub, "razorpay_signature": "bad"}
check("bad checkout signature 400", post("verify", cy, **body).status_code == 400)
fake.subs[cy_sub].update(status="active", current_start=1_900_000_000, current_end=1_902_592_000)
body["razorpay_signature"] = sign("key-secret", f"pay_1|{cy_sub}".encode())
check("another user's subscription 404", post("verify", bo, **body).status_code == 404)
response = post("verify", cy, **body)
check("verify activates", response.status_code == 200 and response.json()["status"] == "ACTIVE")
check("subscribing while active is 409", sub(cy, "STANDARD_MONTHLY").status_code == 409)

# cancel
response = post("cancel", cy)
check("cancel keeps access until period end", response.json()["status"] == "ACTIVE"
      and response.json()["cancel_at_period_end"] and (cy_sub, True) in fake.cancels)
response = post("change-plan", cy, plan_code="STANDARD_MONTHLY")
check("after cancel the same plan can be lined up", response.status_code == 200
      and rows("cy")[-1].status == "SCHEDULED")
check("it is not announced before approval", status(cy)["scheduled_plan_code"] is None)
response = post("change-plan", cy, plan_code="PRO_MONTHLY")
other_next = response.json()["gateway_subscription_id"]
check("or another plan instead", response.status_code == 200)
deliver("subscription.authenticated", other_next)
check("announced once approved", status(cy)["scheduled_plan_code"] == "PRO_MONTHLY")
check("a second one is 409", post("change-plan", cy, plan_code="STANDARD_ANNUAL").status_code == 409)
check("cancel with no plan 409", post("cancel", bo).status_code == 409)

# change plan
di = new_user("di")
check("change-plan needs an active plan", post("change-plan", di, plan_code="PRO_MONTHLY").status_code == 409)
old = activate(di)
check("same plan 400", post("change-plan", di, plan_code="STANDARD_MONTHLY").status_code == 400)
new = post("change-plan", di, plan_code="STANDARD_ANNUAL").json()["gateway_subscription_id"]
scheduled = rows("di")[-1]
check("switch is SCHEDULED at the period end", scheduled.status == "SCHEDULED"
      and fake.subs[new]["start_at"].timestamp() == scheduled.scheduled_start_at.replace(
          tzinfo=fake.subs[new]["start_at"].tzinfo).timestamp())
check("old plan untouched before approval", (old, True) not in fake.cancels
      and status(di)["scheduled_plan_code"] is None)
check("repeat tap returns the same checkout",
      post("change-plan", di, plan_code="STANDARD_ANNUAL").json()["gateway_subscription_id"] == new)
other = post("change-plan", di, plan_code="PRO_MONTHLY").json()["gateway_subscription_id"]
check("another choice replaces an unapproved switch", other != new and (new, False) in fake.cancels)
deliver("subscription.authenticated", other)
check("approval cancels the old plan at cycle end", (old, True) in fake.cancels)
check("and the switch is announced", status(di)["scheduled_plan_code"] == "PRO_MONTHLY")
check("second switch 409", post("change-plan", di, plan_code="STANDARD_ANNUAL").status_code == 409)
response = post("change-plan/cancel", di)
check("cancelling the switch expires it", response.status_code == 200 and rows("di")[-1].status == "EXPIRED"
      and (other, False) in fake.cancels and response.json()["cancel_at_period_end"])
check("nothing left to cancel 409", post("change-plan/cancel", di).status_code == 409)

# round trips: every statement is a trip to the database, so the count is what makes a request slow
from sqlalchemy import event


def statements(call):
    seen = []
    hook = lambda conn, cursor, statement, *rest: seen.append(statement)
    event.listen(database.engine, "before_cursor_execute", hook)
    try:
        call()
    finally:
        event.remove(database.engine, "before_cursor_execute", hook)
    return len(seen)


free_user, paid_user = new_user("eve"), new_user("fay")
activate(paid_user)
trips_used = status(paid_user)["usage"]["trips"]["used"]
check("plans take 1 query", statements(lambda: client.get("/api/billing/plans")) <= 1)
check("status of a paid user takes at most 2 queries",
      statements(lambda: client.get("/api/billing/status", headers=paid_user)) <= 2)
check("status of a free user takes at most 3 queries",
      statements(lambda: client.get("/api/billing/status", headers=free_user)) <= 3)
check("usage is still reported", status(paid_user)["usage"]["trips"]["limit"] == 3 and trips_used == 0
      and status(free_user)["usage"]["chat_messages"]["limit"] == 100)

finish()
