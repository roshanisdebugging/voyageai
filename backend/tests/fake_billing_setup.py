"""Test-only setup for the billing tests: the real app on a throwaway SQLite database, with a fake Razorpay.
Import this first. No network and no Redis jobs: Razorpay calls and the queue are replaced.
"""
import hashlib
import hmac
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import dotenv

# Fake config only. Real .env is never loaded; nothing here reaches Postgres or Razorpay.
FAKE_WEBHOOK_SECRET = "test-webhook-secret"

dotenv.load_dotenv = lambda *a, **k: None
# Placeholder so database.py can import; the engine is swapped for a temporary SQLite one below.
os.environ["DATABASE_URL"] = "postgresql://unused:unused@127.0.0.1:1/unused_replaced_by_sqlite"
os.environ["AI_PROVIDER"] = "mock"
os.environ["BILLING_ENABLED"] = "true"
os.environ["BILLING_STATUS_CACHE_SECONDS"] = "0"      # tests change rows and plans directly and read them back
os.environ["BILLING_CATALOG_CACHE_SECONDS"] = "0"
os.environ["RAZORPAY_KEY_ID"] = "rzp_test_fake"
os.environ["RAZORPAY_KEY_SECRET"] = "key-secret"
os.environ["RAZORPAY_WEBHOOK_SECRET"] = FAKE_WEBHOOK_SECRET

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(tempfile.mkdtemp(prefix='voyageai_billing_'), 'app.db')}",
                                connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import auth  # noqa: E402
import main  # noqa: E402  (runs init_db: tables and plan catalogue)
from routers import ws_app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import payment_models as pm  # noqa: E402
from billing import razorpay_api, routes  # noqa: E402
from models import AuthUser  # noqa: E402
from models_db import AuthUserModel  # noqa: E402

ws_app.SessionLocal = database.SessionLocal
client = TestClient(main.app)
failures = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        failures.append(name)


def finish():
    print(f"\n{len(failures)} failed")
    sys.exit(1 if failures else 0)


class FakeRazorpay:
    def __init__(self):
        self.subs, self.cancels, self.invoices, self.fail = {}, [], {}, None
        for name in ("create_subscription", "fetch_subscription", "cancel_subscription", "fetch_invoice"):
            setattr(razorpay_api, name, getattr(self, name))

    def _maybe_fail(self):
        if self.fail:
            raise razorpay_api.RazorpayError("BAD_REQUEST_ERROR", self.fail)

    def create_subscription(self, gateway_plan_id, total_count, notes, start_at=None):
        self._maybe_fail()
        sub_id = f"sub_{len(self.subs) + 1}"
        self.subs[sub_id] = {"id": sub_id, "status": "created", "notes": notes, "start_at": start_at,
                             "total_count": total_count, "plan_id": gateway_plan_id}
        return self.subs[sub_id]

    def fetch_subscription(self, sub_id):
        return self.subs[sub_id]

    def cancel_subscription(self, sub_id, at_cycle_end):
        self._maybe_fail()
        self.cancels.append((sub_id, at_cycle_end))
        if not at_cycle_end:
            self.subs[sub_id]["status"] = "cancelled"
        return self.subs[sub_id]

    def fetch_invoice(self, invoice_id):
        return self.invoices[invoice_id]


fake = FakeRazorpay()
queued = []
routes.enqueue_billing_event = lambda row_id: queued.append(row_id) or True

_users = {}


def _session_user(db, token):
    user = _users[token]            # KeyError -> 401
    return user, None, None


real_get_session_user = auth.get_session_user   # for tests of the real lookup
auth.get_session_user = _session_user

with database.SessionLocal() as _db:
    for plan in _db.query(pm.SubscriptionPlan).filter(pm.SubscriptionPlan.billing_interval != "NONE"):
        plan.gateway_plan_id = f"plan_{plan.code}"
    _db.commit()


def new_user(name, status="ACTIVE", provider="EMAIL"):
    """Returns request headers for a fresh signed-in user."""
    with database.SessionLocal() as db:
        db.add(AuthUserModel(id=name, provider=provider, provider_user_id=name, status=status,
                             created_at="2026-01-01T00:00:00Z", last_login_at="2026-01-01T00:00:00Z"))
        db.commit()
    _users[name] = AuthUser(id=name, provider=provider, providerUserId=name, status=status,
                            createdAt="2026-01-01T00:00:00Z", lastLoginAt="2026-01-01T00:00:00Z")
    return {"Authorization": f"Bearer {name}"}


def sign(secret, message: bytes):
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def rows(user_id):
    with database.SessionLocal() as db:
        return db.query(pm.UserSubscription).filter_by(user_id=user_id).order_by(pm.UserSubscription.id).all()


def payments(user_id):
    with database.SessionLocal() as db:
        return db.query(pm.Payment).filter_by(user_id=user_id).all()


NOW = int(time.time())
MONTH = 30 * 86400
_events = [0]


def post_webhook(event, sub_id=None, payment=None, at=None, event_id=None, signature=None,
                 start=NOW, end=NOW + MONTH):
    """Sends a signed webhook. Returns (response, stored row id or None)."""
    _events[0] += 1
    data = {}
    if sub_id:
        notes = fake.subs.get(sub_id, {}).get("notes", [])
        data["subscription"] = {"entity": {"id": sub_id, "notes": notes, "current_start": start,
                                           "current_end": end}}
    if payment:
        data["payment"] = {"entity": payment}
    body = json.dumps({"event": event, "created_at": at or NOW + _events[0], "payload": data}).encode()
    before = len(queued)
    response = client.post("/api/webhooks/razorpay", content=body, headers={
        "x-razorpay-signature": signature or sign(FAKE_WEBHOOK_SECRET, body),
        "x-razorpay-event-id": event_id or f"evt_{_events[0]}"})
    return response, queued[-1] if len(queued) > before else None


def deliver(event, sub_id=None, **kwargs):
    """Send a webhook and run the worker's handler on it."""
    from billing.service import apply_webhook_event
    response, row_id = post_webhook(event, sub_id, **kwargs)
    assert response.status_code == 200, response.text
    if row_id is not None:
        with database.SessionLocal() as db:
            apply_webhook_event(db, row_id)
    return row_id


def subscribe(headers, plan="STANDARD_MONTHLY"):
    response = client.post("/api/billing/subscribe", json={"plan_code": plan}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["gateway_subscription_id"]


def activate(headers, plan="STANDARD_MONTHLY"):
    sub_id = subscribe(headers, plan)
    deliver("subscription.activated", sub_id)
    return sub_id


def status(headers):
    return client.get("/api/billing/status", headers=headers).json()
