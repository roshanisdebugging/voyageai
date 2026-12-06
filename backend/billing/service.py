"""Subscribe, switch, cancel, status, and applying Razorpay webhook events.

Razorpay runs the billing cycle; user_subscriptions mirrors it. No grace period: a failed renewal ends paid
access and stops the subscription at Razorpay, so its retries cannot charge a user who has re-subscribed.

Plan switch: the new subscription is a SCHEDULED row starting at the current period end. The old one is
cancelled (at cycle end) only once the new mandate is approved, so an abandoned checkout changes nothing.
"""

import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from billing import razorpay_api, status_cache
from billing.catalog import FREE_PLAN_CODE
from billing.failures import user_message
from billing.razorpay_api import RazorpayError
from payment_models import Payment, SubscriptionPlan, UserSubscription, WebhookEvent

logger = logging.getLogger("voyageai.billing")

TOTAL_COUNT = {"MONTHLY": 120, "YEARLY": 10}       # Razorpay needs an end; both are about ten years
STALE_UNSENT_AFTER = timedelta(minutes=2)          # a row whose Razorpay create never finished
SWEEP_AFTER = timedelta(seconds=60)
MAX_RETRIES = 5
OVER_AT_GATEWAY = ("cancelled", "completed", "expired")
ROWS_LOADED = 50                                   # newest subscription rows read for a status
SHOWN_REASONS = ("PAYMENT_FAILED", "MANDATE_PAUSED", "MANDATE_CANCELLED")
MANUAL_GATEWAY = "MANUAL"                          # a complimentary plan: no Razorpay subscription behind it


class BillingError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass
class PlanStatus:
    plan_code: str
    plan_name: str
    status: str                      # FREE, ACTIVE or CANCELLED
    current_period_end: datetime | None = None
    cancel_at_period_end: bool = False
    scheduled_plan_code: str | None = None
    scheduled_start_at: datetime | None = None
    end_reason: str | None = None
    failure_message: str | None = None
    features: dict = field(default_factory=dict)
    plan_started_at: datetime | None = None      # usage counts from here (billing/limits.py)
    usage: dict = field(default_factory=dict)    # filled by /api/billing/status
    complimentary: bool = False


@dataclass
class SubscribeResult:
    gateway_subscription_id: str
    key_id: str
    plan_code: str


def is_enabled() -> bool:
    return (os.getenv("BILLING_ENABLED", "").strip().lower() == "true"
            and bool(os.getenv("RAZORPAY_KEY_ID")) and bool(os.getenv("RAZORPAY_KEY_SECRET")))


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _utc(value: datetime | None) -> datetime | None:
    """SQLite hands datetimes back without a zone; they were stored as UTC."""
    if value is not None and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _from_unix(value) -> datetime | None:
    return datetime.fromtimestamp(value, timezone.utc) if value else None


# ---------------------------------------------------------------- reading

def features_of(plan: SubscriptionPlan) -> dict:
    return {f.feature_key: {"kind": f.kind, "enabled": f.enabled, "limit": f.limit_value,
                            "reset_period": f.reset_period} for f in plan.features}


def list_plans(db: Session) -> list:
    return (db.query(SubscriptionPlan).options(joinedload(SubscriptionPlan.features))
            .filter(SubscriptionPlan.is_active.is_(True), SubscriptionPlan.is_public.is_(True))
            .order_by(SubscriptionPlan.display_order, SubscriptionPlan.id).all())


def _row(db: Session, user_id: str, status: str) -> UserSubscription | None:
    return (db.query(UserSubscription)
            .filter(UserSubscription.user_id == user_id, UserSubscription.status == status)
            .order_by(UserSubscription.id.desc()).first())


def _lapsed(row: UserSubscription) -> bool:
    end = _utc(row.current_period_end)
    return bool(row.cancel_at_period_end and end and end <= _now())


def _approved(row: UserSubscription) -> bool:
    """A SCHEDULED row whose mandate the user approved. current_period_start is set on approval;
    activation later overwrites it with Razorpay's real period."""
    return row.current_period_start is not None


def _refuse_complimentary(row: UserSubscription | None) -> None:
    if not row or row.gateway != MANUAL_GATEWAY or _lapsed(row):
        return
    end = _utc(row.current_period_end)
    if end:
        raise BillingError(409, f"Your complimentary plan runs until {end:%d %b %Y}. Subscribe after that.")
    raise BillingError(409, "Your plan is complimentary and never expires.")


def _paid_row(db: Session, user_id: str) -> UserSubscription | None:
    active = _row(db, user_id, "ACTIVE")
    if active and not _lapsed(active):
        return active
    cancelled = _row(db, user_id, "CANCELLED")
    if cancelled and cancelled.current_period_end and _utc(cancelled.current_period_end) > _now():
        return cancelled
    return None


def _last_paid_end(rows: list[UserSubscription]) -> datetime | None:
    """When a free user's most recent paid plan stopped. None if they never had one."""
    row = max((r for r in rows if r.current_period_end is not None),
              key=lambda r: _utc(r.current_period_end), default=None)
    if not row:
        return None
    end = _utc(row.current_period_end)
    if row.status == "EXPIRED":                       # a failed or revoked plan stops before its period end
        end = min(end, _utc(row.updated_at))
    return min(end, _now())


def _load_rows(db: Session, user_id: str) -> list[UserSubscription]:
    """The user's newest subscription rows, newest first, each with its plan and the plan's features: one query.
    At most one current and one scheduled row exist, so the newest rows hold everything a status needs."""
    return (db.query(UserSubscription)
            .options(joinedload(UserSubscription.plan).joinedload(SubscriptionPlan.features))
            .filter(UserSubscription.user_id == user_id)
            .order_by(UserSubscription.id.desc()).limit(ROWS_LOADED).all())


def _status_rows(db: Session, user_id: str) -> list:
    """What get_status reads: the user's rows, from the cache when there is a copy. Guests have none."""
    if not user_id:
        return []
    cacheable = not status_cache.has_pending_changes(db)
    if cacheable:
        cached = status_cache.load_rows(user_id)
        if cached is not None:
            return cached
    rows = _load_rows(db, user_id)
    if cacheable:
        status_cache.store_rows(user_id, rows)
    return rows


def _newest(rows: list[UserSubscription], status: str) -> UserSubscription | None:
    return next((r for r in rows if r.status == status), None)


def get_status(db: Session, user_id: str) -> PlanStatus:
    """Same rules as _paid_row and _last_paid_end, read from one query's rows instead of one query each."""
    rows = _status_rows(db, user_id)
    row = None
    active = _newest(rows, "ACTIVE")
    cancelled = _newest(rows, "CANCELLED")
    if active and not _lapsed(active):
        row = active
    elif cancelled and cancelled.current_period_end and _utc(cancelled.current_period_end) > _now():
        row = cancelled
    if row:
        result = PlanStatus(row.plan.code, row.plan.name, row.status, _utc(row.current_period_end),
                            row.cancel_at_period_end, features=features_of(row.plan),
                            plan_started_at=_utc(row.scheduled_start_at),
                            complimentary=row.gateway == MANUAL_GATEWAY)
        scheduled = _newest(rows, "SCHEDULED")
        if scheduled and _approved(scheduled):            # only an approved switch is announced
            result.scheduled_plan_code = scheduled.plan.code
            result.scheduled_start_at = _utc(scheduled.scheduled_start_at)
        return result

    free = status_cache.free_plan(lambda: (db.query(SubscriptionPlan).options(joinedload(SubscriptionPlan.features))
                                           .filter(SubscriptionPlan.code == FREE_PLAN_CODE).one()))
    result = PlanStatus(free.code, free.name, "FREE", features=features_of(free),
                        plan_started_at=_last_paid_end(rows))
    last = next((r for r in rows if r.status != "PENDING" and r.end_reason != "REPLACED"), None)
    if last and last.end_reason in SHOWN_REASONS:
        result.end_reason = last.end_reason
        result.failure_message = user_message(last.last_failure_code, last.last_failure_message, last.end_reason)
    return result


# ---------------------------------------------------------------- gateway helpers

def _stop_at_gateway(row: UserSubscription) -> None:
    """Cancel now at Razorpay. Already over counts as done; any other failure is raised."""
    if not row.gateway_subscription_id:
        return
    try:
        razorpay_api.cancel_subscription(row.gateway_subscription_id, at_cycle_end=False)
    except RazorpayError:
        if razorpay_api.fetch_subscription(row.gateway_subscription_id).get("status") not in OVER_AT_GATEWAY:
            raise


def _expire(row: UserSubscription, reason: str) -> None:
    row.status = "EXPIRED"
    row.end_reason = reason


def _purchasable_plan(db: Session, plan_code: str) -> SubscriptionPlan:
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.code == plan_code,
                                             SubscriptionPlan.is_active.is_(True)).first()
    if not plan:
        raise BillingError(404, "That plan does not exist")
    if plan.billing_interval == "NONE":
        raise BillingError(400, "The free plan cannot be bought")
    if not plan.gateway_plan_id:
        raise BillingError(409, "That plan is not available yet")
    return plan


def _result(row: UserSubscription, plan: SubscriptionPlan) -> SubscribeResult:
    return SubscribeResult(row.gateway_subscription_id, os.getenv("RAZORPAY_KEY_ID", ""), plan.code)


def _create(db: Session, user_id: str, plan: SubscriptionPlan, **fields) -> SubscribeResult:
    """Insert the local row first (so webhooks can find it by its id), then create it at Razorpay."""
    row = UserSubscription(user_id=user_id, plan_id=plan.id, **fields)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BillingError(409, "A subscription is already being set up. Try again in a moment.")
    try:
        entity = razorpay_api.create_subscription(
            plan.gateway_plan_id, TOTAL_COUNT[plan.billing_interval],
            {"user_id": user_id, "local_subscription_id": str(row.id)},
            start_at=_utc(row.scheduled_start_at))
    except RazorpayError as err:
        db.delete(row)
        db.commit()
        raise BillingError(502, f"Razorpay could not start the subscription: {err.description}")
    row.gateway_subscription_id = entity["id"]
    db.commit()
    return _result(row, plan)


def _drop(db: Session, row: UserSubscription) -> None:
    """Abandon a row that never became active."""
    _stop_at_gateway(row)
    _expire(row, "REPLACED")
    db.commit()


def _reusable(db: Session, row: UserSubscription, plan: SubscriptionPlan) -> bool:
    """True if this unfinished row can be handed back for checkout; otherwise it is dropped."""
    if row.plan_id == plan.id:
        if row.gateway_subscription_id:
            return True
        if _utc(row.created_at) > _now() - STALE_UNSENT_AFTER:
            raise BillingError(409, "A subscription is already being set up. Try again in a moment.")
    _drop(db, row)
    return False


# ---------------------------------------------------------------- user actions

def start_subscription(db: Session, user, plan_code: str) -> SubscribeResult:
    plan = _purchasable_plan(db, plan_code)
    active = _row(db, user.id, "ACTIVE")
    _refuse_complimentary(active)
    if active:
        if not _lapsed(active):
            if active.cancel_at_period_end:
                end = _utc(active.current_period_end)
                raise BillingError(409, f"Your plan ends on {end:%d %b %Y}. Subscribe again after that.")
            raise BillingError(409, "You already have a plan. Use Change plan.")
        active.status = "CANCELLED"
        active.end_reason = active.end_reason or "USER_CANCELLED"
        db.commit()

    scheduled = _row(db, user.id, "SCHEDULED")
    if scheduled:
        _drop(db, scheduled)
    pending = _row(db, user.id, "PENDING")
    if pending and _reusable(db, pending, plan):
        return _result(pending, plan)
    return _create(db, user.id, plan)


def schedule_plan_change(db: Session, user, plan_code: str) -> SubscribeResult:
    """Line up the next plan from the current period end. A cancelled plan that is still running may
    pick any plan, its own included."""
    current = _paid_row(db, user.id)
    if not current:
        raise BillingError(409, "There is no active plan to change")
    _refuse_complimentary(current)
    plan = _purchasable_plan(db, plan_code)
    ending = current.status == "CANCELLED" or current.cancel_at_period_end
    if plan.id == current.plan_id and not ending:
        raise BillingError(400, "You are already on that plan")
    end = _utc(current.current_period_end)
    if not end or end <= _now():
        raise BillingError(409, "Your renewal is being processed. Try again shortly.")

    scheduled = _row(db, user.id, "SCHEDULED")
    if scheduled and _approved(scheduled):
        raise BillingError(409, f"You already have a plan starting on {end:%d %b %Y}. Cancel it first.")
    if scheduled:
        if _utc(scheduled.scheduled_start_at) != end:
            _drop(db, scheduled)
        elif _reusable(db, scheduled, plan):
            return _result(scheduled, plan)
    return _create(db, user.id, plan, status="SCHEDULED", replaces_subscription_id=current.id,
                   scheduled_start_at=end)


def cancel_scheduled_change(db: Session, user) -> PlanStatus:
    scheduled = _row(db, user.id, "SCHEDULED")
    if not scheduled:
        raise BillingError(409, "There is no scheduled plan change")
    try:
        _drop(db, scheduled)
    except RazorpayError as err:
        raise BillingError(502, f"Razorpay could not cancel the change: {err.description}")
    return get_status(db, user.id)


def cancel_at_period_end(db: Session, user) -> PlanStatus:
    current = _row(db, user.id, "ACTIVE")
    _refuse_complimentary(current)
    if not current or _lapsed(current):
        raise BillingError(409, "There is no active plan to cancel")
    try:
        scheduled = _row(db, user.id, "SCHEDULED")
        if scheduled:
            _drop(db, scheduled)
        if not current.cancel_at_period_end:
            razorpay_api.cancel_subscription(current.gateway_subscription_id, at_cycle_end=True)
            current.cancel_at_period_end = True
            db.commit()
    except RazorpayError as err:
        raise BillingError(502, f"Razorpay could not cancel the plan: {err.description}")
    return get_status(db, user.id)


def confirm_checkout(db: Session, user, payment_id: str, subscription_id: str, signature: str) -> PlanStatus:
    """The browser's checkout result. A faster path to what the webhook will say anyway."""
    if not razorpay_api.verify_checkout_signature(payment_id, subscription_id, signature):
        raise BillingError(400, "Payment signature does not match")
    row = db.query(UserSubscription).filter(UserSubscription.gateway_subscription_id == subscription_id,
                                            UserSubscription.user_id == user.id).first()
    if not row:
        raise BillingError(404, "Subscription not found")
    try:
        sync_from_gateway(db, row, razorpay_api.fetch_subscription(subscription_id), None)
        db.commit()
    except RazorpayError as err:
        db.rollback()
        raise BillingError(502, f"Could not confirm with Razorpay yet: {err.description}")
    return get_status(db, user.id)


# ---------------------------------------------------------------- state changes (no commit)

def _approve_switch(db: Session, row: UserSubscription) -> None:
    """The new mandate is approved: let the old subscription run out instead of renewing."""
    old = db.get(UserSubscription, row.replaces_subscription_id) if row.replaces_subscription_id else None
    if old and old.status == "ACTIVE" and not old.cancel_at_period_end:
        razorpay_api.cancel_subscription(old.gateway_subscription_id, at_cycle_end=True)
        old.cancel_at_period_end = True
    row.current_period_start = row.current_period_start or row.scheduled_start_at     # see _approved


def _activate(db: Session, row: UserSubscription, entity: dict) -> None:
    others = db.query(UserSubscription).filter(
        UserSubscription.user_id == row.user_id, UserSubscription.id != row.id,
        (UserSubscription.status.in_(("PENDING", "ACTIVE")))
        | (UserSubscription.id == row.replaces_subscription_id)).all()
    for other in others:
        if not (other.cancel_at_period_end and _lapsed(other)) and other.status != "CANCELLED":
            _stop_at_gateway(other)
        _expire(other, "REPLACED")
    db.flush()                       # free the one-current-row index before this row takes it
    row.status = "ACTIVE"
    row.end_reason = row.last_failure_code = row.last_failure_message = None
    # When this plan started: set once, on first activation (a switch already carries its planned date).
    if not row.scheduled_start_at or _utc(row.scheduled_start_at) > _now():
        row.scheduled_start_at = _now()
    start, end = _from_unix(entity.get("current_start")), _from_unix(entity.get("current_end"))
    if end and (not row.current_period_end or end >= _utc(row.current_period_end)):
        row.current_period_start, row.current_period_end = start, end


def _fail(db: Session, row: UserSubscription, reason: str) -> None:
    _stop_at_gateway(row)
    if row.status == "ACTIVE":
        scheduled = _row(db, row.user_id, "SCHEDULED")
        # An approved switch is a separate mandate and still starts on its date; an unapproved one is dropped.
        if scheduled and not _approved(scheduled):
            _stop_at_gateway(scheduled)
            _expire(scheduled, "REPLACED")
    _expire(row, reason)


def _cancelled(db: Session, row: UserSubscription) -> None:
    if row.cancel_at_period_end:                          # we asked for it
        switching = db.query(UserSubscription.id).filter(
            UserSubscription.replaces_subscription_id == row.id,
            (UserSubscription.status == "ACTIVE")
            | ((UserSubscription.status == "SCHEDULED") & UserSubscription.current_period_start.is_not(None))).first()
        row.status = "CANCELLED"
        row.end_reason = "REPLACED" if switching else "USER_CANCELLED"
    else:
        _expire(row, "MANDATE_CANCELLED")


def sync_from_gateway(db: Session, row: UserSubscription, entity: dict, event_at: datetime | None,
                      status: str | None = None) -> None:
    """Bring a row in line with a Razorpay subscription entity. `status` overrides entity["status"]."""
    if row.status in ("EXPIRED", "CANCELLED"):            # finished rows are never revived
        return
    last = _utc(row.last_gateway_event_at)
    if event_at:
        if last and event_at < last:
            return
        row.last_gateway_event_at = event_at

    status = status or entity.get("status")
    if status == "authenticated":
        if row.status == "SCHEDULED":
            _approve_switch(db, row)
    elif status == "active":
        _activate(db, row, entity)
    elif status in ("pending", "halted"):
        _fail(db, row, "PAYMENT_FAILED")
    elif status == "paused":
        _fail(db, row, "MANDATE_PAUSED")
    elif status == "cancelled":
        _cancelled(db, row)
    elif status == "completed":
        _expire(row, "COMPLETED")


# ---------------------------------------------------------------- webhooks

EVENT_STATUS = {
    "subscription.authenticated": "authenticated",
    "subscription.activated": "active",
    "subscription.charged": "active",
    "subscription.pending": "pending",
    "subscription.halted": "halted",
    "subscription.paused": "paused",
    "subscription.cancelled": "cancelled",
    "subscription.completed": "completed",
}


def _entity(payload: dict, name: str) -> dict:
    return ((payload.get("payload") or {}).get(name) or {}).get("entity") or {}


def _find_row(db: Session, gateway_id: str | None, notes) -> UserSubscription | None:
    if gateway_id:
        row = db.query(UserSubscription).filter(UserSubscription.gateway_subscription_id == gateway_id).first()
        if row:
            return row
    local = notes.get("local_subscription_id") if isinstance(notes, dict) else None  # empty notes arrive as []
    if local and str(local).isdigit():
        row = db.get(UserSubscription, int(local))
        if row and row.user_id == notes.get("user_id") and row.gateway_subscription_id in (None, gateway_id):
            row.gateway_subscription_id = gateway_id
            return row
    return None


def _record_payment(db: Session, row: UserSubscription, payment: dict, status: str,
                    period: dict | None = None) -> None:
    if not payment.get("id"):
        return
    record = db.query(Payment).filter(Payment.gateway_payment_id == payment["id"]).first()
    if record and record.status == "SUCCESS":
        return
    if not record:
        record = Payment(user_id=row.user_id, subscription_id=row.id, gateway_payment_id=payment["id"])
        db.add(record)
    record.gateway_invoice_id = payment.get("invoice_id")
    record.amount_minor = payment.get("amount") or 0
    record.currency = payment.get("currency") or "INR"
    record.status = status
    if status == "SUCCESS":
        record.paid_at = _from_unix(payment.get("created_at")) or _now()
        record.billing_period_start = _from_unix((period or {}).get("current_start"))
        record.billing_period_end = _from_unix((period or {}).get("current_end"))
    else:
        record.failure_code = payment.get("error_reason") or payment.get("error_code")
        record.failure_message = (payment.get("error_description") or "")[:500] or None


def _payment_failed(db: Session, payment: dict) -> None:
    gateway_id = payment.get("subscription_id")
    if not gateway_id and payment.get("invoice_id"):       # the invoice names the subscription
        gateway_id = razorpay_api.fetch_invoice(payment["invoice_id"]).get("subscription_id")
    row = _find_row(db, gateway_id, None) if gateway_id else None
    if not row:
        return
    _record_payment(db, row, payment, "FAILED")
    row.last_failure_code = payment.get("error_reason") or payment.get("error_code")
    row.last_failure_message = (payment.get("error_description") or "")[:500] or None


def _handle(db: Session, event_type: str, payload: dict) -> None:
    if event_type == "payment.failed":
        _payment_failed(db, _entity(payload, "payment"))
        return
    status = EVENT_STATUS.get(event_type)
    if not status:
        return
    entity = _entity(payload, "subscription")
    row = _find_row(db, entity.get("id"), entity.get("notes"))
    if not row:
        logger.warning("Webhook %s for an unknown subscription %s", event_type, entity.get("id"))
        return
    if event_type == "subscription.charged":              # money moved: record it even if the event is old
        _record_payment(db, row, _entity(payload, "payment"), "SUCCESS", entity)
    sync_from_gateway(db, row, entity, _from_unix(payload.get("created_at")), status)


def apply_webhook_event(db: Session, webhook_event_id: int) -> None:
    event = (db.query(WebhookEvent).filter(WebhookEvent.id == webhook_event_id)
             .with_for_update(skip_locked=True).first())
    if not event or event.processed:
        db.rollback()
        return
    try:
        _handle(db, event.event_type, event.payload)
        event.processed = True
        event.processed_at = _now()
        event.processing_error = None
        db.commit()
    except Exception as err:
        db.rollback()
        logger.error("Webhook event %s failed: %s", webhook_event_id, type(err).__name__)
        failed = db.get(WebhookEvent, webhook_event_id)
        failed.processing_error = f"{type(err).__name__}: {err}"[:1000]
        failed.retry_count += 1
        db.commit()


def pending_event_ids(db: Session) -> list:
    """Events the queue missed or that failed, oldest first."""
    rows = (db.query(WebhookEvent.id)
            .filter(WebhookEvent.processed.is_(False), WebhookEvent.retry_count < MAX_RETRIES,
                    WebhookEvent.received_at < _now() - SWEEP_AFTER)
            .order_by(WebhookEvent.id).limit(100).all())
    return [row_id for (row_id,) in rows]
