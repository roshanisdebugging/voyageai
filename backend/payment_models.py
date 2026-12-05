"""
Subscription and payment tables for Razorpay Subscriptions (billing/).

Razorpay runs the billing cycle; these tables mirror what its webhooks report.
  subscription_plans, plan_features  the plan catalogue (billing/seed.py)
  user_subscriptions                 one row per Razorpay subscription
  payments                           one row per charge attempt
  webhook_events                     inbox, unique on the gateway's event id
  usage_events                       quota metering (not written yet)

Financial rows use ondelete="RESTRICT": users with payment records are deactivated, not deleted.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

import models_db  # noqa: F401  (auth_users must be registered for the foreign keys)
from database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _created_at():
    return Column(DateTime(timezone=True), default=_utcnow, server_default=func.now(), nullable=False)


def _updated_at():
    return Column(DateTime(timezone=True), default=_utcnow, server_default=func.now(),
                  onupdate=_utcnow, nullable=False)


def _partial_unique(name: str, column: str, where: str) -> Index:
    return Index(name, column, unique=True, postgresql_where=text(where), sqlite_where=text(where))


class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    __table_args__ = (
        CheckConstraint("amount_minor >= 0", name="check_plan_amount_non_negative"),
        CheckConstraint("billing_interval IN ('NONE','MONTHLY','YEARLY')", name="check_plan_interval"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(40), unique=True, nullable=False)          # stable key; never renamed
    name = Column(String(100), nullable=False)                      # display name; editable
    amount_minor = Column(Integer, nullable=False, default=0)       # paise or cents
    currency = Column(String(3), nullable=False, default="INR")
    billing_interval = Column(String(20), nullable=False, default="NONE")
    price_includes_tax = Column(Boolean, nullable=False, default=True)
    gateway_plan_id = Column(String(100), unique=True, nullable=True)  # scripts/sync_razorpay_plans.py
    is_active = Column(Boolean, nullable=False, default=True)
    is_public = Column(Boolean, nullable=False, default=True)
    display_order = Column(Integer, nullable=False, default=0)
    created_at = _created_at()
    updated_at = _updated_at()

    features = relationship("PlanFeature", back_populates="plan", cascade="all, delete-orphan",
                            order_by="PlanFeature.id")


class PlanFeature(Base):
    __tablename__ = "plan_features"
    __table_args__ = (
        UniqueConstraint("plan_id", "feature_key", name="uq_plan_feature"),
        CheckConstraint("limit_value IS NULL OR limit_value >= 0", name="check_feature_limit_non_negative"),
        CheckConstraint("kind IN ('COUNTER','CAP','FLAG')", name="check_feature_kind"),
        CheckConstraint("reset_period IN ('NONE','MONTHLY','LIFETIME')", name="check_feature_reset"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("subscription_plans.id", ondelete="CASCADE"), nullable=False)
    feature_key = Column(String(50), nullable=False)
    kind = Column(String(10), nullable=False)
    enabled = Column(Boolean, nullable=False, default=True)
    limit_value = Column(Integer, nullable=True)                    # NULL = unlimited
    reset_period = Column(String(20), nullable=False, default="NONE")
    created_at = _created_at()
    updated_at = _updated_at()

    plan = relationship("SubscriptionPlan", back_populates="features")


class UserSubscription(Base):
    __tablename__ = "user_subscriptions"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING','SCHEDULED','ACTIVE','CANCELLED','EXPIRED')",
                        name="check_subscription_status"),
        CheckConstraint(
            "end_reason IS NULL OR end_reason IN ('USER_CANCELLED','PAYMENT_FAILED','MANDATE_PAUSED',"
            "'MANDATE_CANCELLED','COMPLETED','REPLACED')",
            name="check_subscription_end_reason"),
        _partial_unique("uq_one_current_subscription_per_user", "user_id", "status IN ('PENDING','ACTIVE')"),
        _partial_unique("uq_one_scheduled_subscription_per_user", "user_id", "status = 'SCHEDULED'"),
        Index("ix_user_subscriptions_user_id", "user_id"),
        Index("ix_user_subscriptions_plan_id", "plan_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("auth_users.id", ondelete="RESTRICT"), nullable=False)
    plan_id = Column(Integer, ForeignKey("subscription_plans.id", ondelete="RESTRICT"), nullable=False)
    status = Column(String(20), nullable=False, default="PENDING")
    gateway = Column(String(30), nullable=False, default="RAZORPAY")
    gateway_customer_id = Column(String(100), nullable=True)
    gateway_subscription_id = Column(String(100), unique=True, nullable=True)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    cancel_at_period_end = Column(Boolean, nullable=False, default=False)
    last_gateway_event_at = Column(DateTime(timezone=True), nullable=True)   # out-of-order guard
    replaces_subscription_id = Column(Integer, ForeignKey("user_subscriptions.id", ondelete="RESTRICT"),
                                      nullable=True)                         # plan switch
    scheduled_start_at = Column(DateTime(timezone=True), nullable=True)
    end_reason = Column(String(30), nullable=True)
    last_failure_code = Column(String(100), nullable=True)
    last_failure_message = Column(String(500), nullable=True)
    created_at = _created_at()
    updated_at = _updated_at()

    plan = relationship("SubscriptionPlan")


class UsageEvent(Base):
    __tablename__ = "usage_events"
    __table_args__ = (
        UniqueConstraint("user_id", "feature_key", "request_id", name="uq_user_feature_request"),
        CheckConstraint("quantity > 0", name="check_usage_quantity_positive"),
        Index("idx_usage_user_feature_time", "user_id", "feature_key", "occurred_at"),
        Index("idx_usage_user_feature_period", "user_id", "feature_key", "period_start"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False)
    feature_key = Column(String(50), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    reference_type = Column(String(30), nullable=True)              # trip, itinerary, chat_session
    reference_id = Column(String(100), nullable=True)
    request_id = Column(String(100), nullable=False)                # idempotency token
    occurred_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    timezone = Column(String(64), nullable=False, default="Asia/Kolkata")
    period_start = Column(Date, nullable=False)                     # user's local date bucket


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount_minor >= 0", name="check_payment_amount_non_negative"),
        CheckConstraint("status IN ('SUCCESS','FAILED','REFUNDED')", name="check_payment_status"),
        Index("ix_payments_user_id", "user_id"),
        Index("ix_payments_subscription_id", "subscription_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("auth_users.id", ondelete="RESTRICT"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("user_subscriptions.id", ondelete="RESTRICT"), nullable=False)
    gateway_payment_id = Column(String(100), unique=True, nullable=False)
    gateway_invoice_id = Column(String(100), nullable=True)
    amount_minor = Column(Integer, nullable=False)
    currency = Column(String(3), nullable=False, default="INR")
    status = Column(String(20), nullable=False)
    billing_period_start = Column(DateTime(timezone=True), nullable=True)
    billing_period_end = Column(DateTime(timezone=True), nullable=True)
    paid_at = Column(DateTime(timezone=True), nullable=True)
    failure_code = Column(String(100), nullable=True)
    failure_message = Column(String(500), nullable=True)
    created_at = _created_at()
    updated_at = _updated_at()


class WebhookEvent(Base):
    __tablename__ = "webhook_events"
    __table_args__ = (
        UniqueConstraint("gateway", "gateway_event_id", name="uq_gateway_event"),
        Index("ix_webhook_events_queue", "received_at",
              postgresql_where=text("processed = FALSE"), sqlite_where=text("processed = 0")),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    gateway = Column(String(30), nullable=False, default="RAZORPAY")
    gateway_event_id = Column(String(150), nullable=False)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON().with_variant(JSONB, "postgresql"), nullable=False)
    processed = Column(Boolean, nullable=False, default=False)
    processing_error = Column(String(1000), nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)
    received_at = _created_at()
    processed_at = Column(DateTime(timezone=True), nullable=True)
