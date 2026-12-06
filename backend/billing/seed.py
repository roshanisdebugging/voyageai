"""Writes the plan catalogue into the database. Existing plans are never overwritten."""

from sqlalchemy.orm import Session

from billing.catalog import PLANS
from payment_models import PlanFeature, SubscriptionPlan


def seed_plans(db: Session) -> None:
    existing = {code for (code,) in db.query(SubscriptionPlan.code).all()}
    for entry in PLANS:
        if entry["code"] in existing:
            continue
        fields = {k: v for k, v in entry.items() if k != "features"}
        plan = SubscriptionPlan(**fields)
        plan.features = [PlanFeature(**feature) for feature in entry["features"]]
        db.add(plan)
    db.commit()
