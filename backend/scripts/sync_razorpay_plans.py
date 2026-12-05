"""Create a Razorpay Plan for every active paid plan that has none, and store its id.

Run from backend/ once per Razorpay account (test, then live): python -m scripts.sync_razorpay_plans
Switching accounts on one database means clearing subscription_plans.gateway_plan_id first.
"""

import sys

import database
from billing import razorpay_api
from billing.seed import seed_plans
from payment_models import SubscriptionPlan


def main() -> int:
    database.init_db()
    failed = 0
    with database.SessionLocal() as db:
        seed_plans(db)
        plans = db.query(SubscriptionPlan).filter(
            SubscriptionPlan.is_active.is_(True), SubscriptionPlan.billing_interval != "NONE",
            SubscriptionPlan.gateway_plan_id.is_(None)).order_by(SubscriptionPlan.display_order).all()
        for plan in plans:
            try:
                plan.gateway_plan_id = razorpay_api.create_plan(plan)
                db.commit()
                print(f"created  {plan.code}: {plan.gateway_plan_id}")
            except razorpay_api.RazorpayError as err:
                failed += 1
                print(f"FAILED   {plan.code} ({plan.currency}): {err.description}")
        if not plans:
            print("Nothing to do: every active paid plan already has a Razorpay plan.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
