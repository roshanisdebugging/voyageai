"""Razorpay webhooks and the worker handler. Run from backend/: python -m tests.test_billing_webhook"""
from datetime import datetime, timedelta, timezone

from tests.fake_billing_setup import (MONTH, NOW, activate, check, client, database, deliver, fake, finish, new_user,
                                   payments, pm, post_webhook, queued, rows, status, subscribe)

from billing.service import apply_webhook_event, pending_event_ids


def stored():
    with database.SessionLocal() as db:
        return db.query(pm.WebhookEvent).count()


def last(user):
    row = rows(user)[-1]
    return row.status, row.end_reason


def charge(pay_id):
    return {"id": pay_id, "amount": 29900, "currency": "INR", "invoice_id": f"inv_{pay_id}", "created_at": NOW}


# receiving
response, _ = post_webhook("subscription.activated", "sub_x", signature="bad")
check("bad signature 400, nothing stored", response.status_code == 400 and stored() == 0)
response, row_id = post_webhook("order.paid", event_id="dup")
check("valid event stored and queued", response.status_code == 200 and queued == [row_id] and stored() == 1)
response, again = post_webhook("order.paid", event_id="dup")
check("duplicate event id is one row", response.status_code == 200 and again is None and stored() == 1)
check("unknown event does nothing", deliver("order.paid") is not None)

# lifecycle
a = new_user("a")
sub = subscribe(a)
deliver("subscription.authenticated", sub)
check("authenticated stays PENDING", last("a") == ("PENDING", None))
deliver("subscription.charged", sub, payment=charge("pay_a"))
check("charged activates and records a payment", last("a")[0] == "ACTIVE"
      and [p.status for p in payments("a")] == ["SUCCESS"])
deliver("subscription.charged", sub, payment=charge("pay_a"))
check("replayed charge is one payment", len(payments("a")) == 1)
deliver("subscription.pending", sub, at=NOW - 1000)
check("an older event is ignored", last("a")[0] == "ACTIVE")
deliver("subscription.completed", sub)
check("completed expires", last("a") == ("EXPIRED", "COMPLETED"))
deliver("subscription.activated", sub)
check("a finished row is not revived", last("a")[0] == "EXPIRED")

# failed renewal: no grace period
for name, event in (("b", "subscription.pending"), ("h", "subscription.halted")):
    user = new_user(name)
    sub = activate(user)
    fake.invoices[f"inv_{name}"] = {"subscription_id": sub}
    deliver("payment.failed", payment={"id": f"pay_{name}", "amount": 29900, "invoice_id": f"inv_{name}",
                                       "error_code": "BAD_REQUEST_ERROR", "error_reason": "insufficient_funds"})
    deliver(event, sub)
    check(f"{event}: EXPIRED at once and stopped at Razorpay",
          last(name) == ("EXPIRED", "PAYMENT_FAILED") and (sub, False) in fake.cancels)
    check(f"{event}: back on free with the reason", status(user)["plan_code"] == "FREE_TRIAL"
          and "insufficient balance" in status(user)["failure_message"]
          and [p.status for p in payments(name)] == ["FAILED"])
    subscribe(user)
    check(f"{event}: can subscribe again, message kept", "insufficient" in status(user)["failure_message"])

p = new_user("p")
deliver("subscription.paused", activate(p))
check("paused mandate", last("p") == ("EXPIRED", "MANDATE_PAUSED") and "paused" in status(p)["failure_message"])

c = new_user("c")
deliver("subscription.cancelled", activate(c))
check("cancel we didn't ask for", last("c") == ("EXPIRED", "MANDATE_CANCELLED"))

d = new_user("d")
sub = activate(d)
client.post("/api/billing/cancel", headers=d)
deliver("subscription.cancelled", sub)
check("cancel we asked for keeps access", last("d") == ("CANCELLED", "USER_CANCELLED")
      and status(d)["status"] == "CANCELLED")

# plan switch
s = new_user("s")
old = activate(s)
new = client.post("/api/billing/change-plan", json={"plan_code": "STANDARD_ANNUAL"},
                  headers=s).json()["gateway_subscription_id"]
deliver("subscription.authenticated", new)
check("switch stays SCHEDULED once approved", [r.status for r in rows("s")] == ["ACTIVE", "SCHEDULED"])
deliver("subscription.activated", new, start=NOW + MONTH, end=NOW + 13 * MONTH)
check("new plan takes over", [(r.status, r.end_reason) for r in rows("s")]
      == [("EXPIRED", "REPLACED"), ("ACTIVE", None)] and status(s)["plan_code"] == "STANDARD_ANNUAL")

# the gateway id is not stored yet: found through notes
n = new_user("n")
sub = subscribe(n)
with database.SessionLocal() as db:
    db.query(pm.UserSubscription).filter_by(user_id="n").update({"gateway_subscription_id": None})
    db.commit()
deliver("subscription.activated", sub)
check("matched by notes", rows("n")[0].status == "ACTIVE" and rows("n")[0].gateway_subscription_id == sub)

# a handler error is recorded and retried by the sweep
r = new_user("r")
sub = activate(r)
fake.fail = "gateway down"
fake.subs[sub]["status"] = "active"
row_id = deliver("subscription.pending", sub)
with database.SessionLocal() as db:
    event = db.get(pm.WebhookEvent, row_id)
    check("error recorded, nothing changed", not event.processed and event.retry_count == 1
          and "gateway down" in event.processing_error and last("r")[0] == "ACTIVE")
    event.received_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db.commit()
fake.fail = None
with database.SessionLocal() as db:
    check("sweep finds it", row_id in pending_event_ids(db))
    apply_webhook_event(db, row_id)
check("retry succeeds", last("r") == ("EXPIRED", "PAYMENT_FAILED"))

finish()
