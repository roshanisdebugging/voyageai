"""Give existing users a complimentary plan (Pro by default): no payment, no Razorpay subscription.

Run from backend/:
    python -m scripts.grant_complimentary --signed-up-before 2026-12-31 --dry-run
    python -m scripts.grant_complimentary --signed-up-before 2026-12-31 [--plan PRO_MONTHLY] [--until 2027-12-31]

Both dates are inclusive. A date without a time means the end of that day in India. Without --until the plan
never ends. Guests, inactive accounts and anyone already on (or switching to) a plan are skipped, so
re-running is safe. Rollback: docs/subscriptions.sql.
"""

import argparse
import sys
from datetime import datetime, time, timedelta, timezone

import database
from billing.service import MANUAL_GATEWAY, _lapsed, _now, _paid_row, _row
from models_db import AuthUserModel
from payment_models import SubscriptionPlan, UserSubscription

IST = timezone(timedelta(hours=5, minutes=30))


def parse_date(value: str) -> datetime:
    """ISO date or datetime -> aware UTC. Raises ValueError."""
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if len(value.strip()) == 10:
        parsed = datetime.combine(parsed.date(), time.max)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=IST)
    return parsed.astimezone(timezone.utc)


def _signed_up_by(user: AuthUserModel, cutoff: datetime) -> bool:
    try:
        created = datetime.fromisoformat(user.created_at.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        print(f"WARNING  {user.id}: unreadable created_at, skipped")
        return False
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    return created <= cutoff


def grant(db, cutoff: datetime, plan_code: str = "PRO_MONTHLY", until: datetime | None = None,
          dry_run: bool = False) -> tuple[int, int]:
    """Returns (granted, skipped). One transaction."""
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.code == plan_code).first()
    if not plan or plan.billing_interval == "NONE":
        raise ValueError(f"{plan_code} is not a paid plan")
    if until and until <= _now():
        raise ValueError("--until is in the past")
    granted = skipped = 0
    users = db.query(AuthUserModel).filter(AuthUserModel.provider != "GUEST", AuthUserModel.status == "ACTIVE")
    for user in users.order_by(AuthUserModel.id):
        if not _signed_up_by(user, cutoff) or _paid_row(db, user.id) or _row(db, user.id, "SCHEDULED"):
            skipped += 1
            continue
        granted += 1
        if dry_run:
            continue
        old = _row(db, user.id, "ACTIVE")
        if old and _lapsed(old):                    # free the one-current-row index
            old.status = "CANCELLED"
            old.end_reason = old.end_reason or "USER_CANCELLED"
            db.flush()
        db.add(UserSubscription(user_id=user.id, plan_id=plan.id, status="ACTIVE", gateway=MANUAL_GATEWAY,
                                scheduled_start_at=_now(), current_period_end=until,
                                cancel_at_period_end=until is not None))
    if dry_run:
        db.rollback()
    else:
        db.commit()
    return granted, skipped


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Grant a complimentary plan to existing users.")
    parser.add_argument("--signed-up-before", required=True, type=parse_date, metavar="DATE")
    parser.add_argument("--plan", default="PRO_MONTHLY")
    parser.add_argument("--until", type=parse_date, metavar="DATE")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    database.init_db()
    with database.SessionLocal() as db:
        try:
            granted, skipped = grant(db, args.signed_up_before, args.plan, args.until, args.dry_run)
        except ValueError as err:
            print(err)
            return 1
    print(f"{'Would grant' if args.dry_run else 'Granted'} {args.plan} to {granted} user(s); skipped {skipped}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
