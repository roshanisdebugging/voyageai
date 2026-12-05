"""Billing tables and plan catalogue. Run from backend/: python -m tests.test_billing_models"""
from tests.fake_billing_setup import check, database, finish, pm

from sqlalchemy.orm import configure_mappers

from billing.seed import seed_plans

configure_mappers()
with database.SessionLocal() as db:
    seed_plans(db)
    plans = {p.code: p for p in db.query(pm.SubscriptionPlan)}
    check("four plans after seeding twice", len(plans) == 4)

    def limits(code):
        return {f.feature_key: (f.enabled, f.limit_value, f.reset_period) for f in plans[code].features}

    check("trial limits", limits("FREE_TRIAL") == {
        "trips": (True, 5, "LIFETIME"), "trip_max_days": (True, 3, "NONE"),
        "chat_messages": (True, 100, "LIFETIME"), "place_details": (False, None, "NONE")})
    for code, trips, days, messages in (("STANDARD_MONTHLY", 3, 15, 600), ("STANDARD_ANNUAL", 3, 15, 600),
                                        ("PRO_MONTHLY", 10, 30, 2500)):
        check(f"{code} limits", limits(code) == {
            "trips": (True, trips, "MONTHLY"), "trip_max_days": (True, days, "NONE"),
            "chat_messages": (True, messages, "MONTHLY"), "place_details": (True, None, "NONE")})
    check("prices", [(plans[c].amount_minor, plans[c].currency) for c in
                     ("FREE_TRIAL", "STANDARD_MONTHLY", "STANDARD_ANNUAL", "PRO_MONTHLY")]
          == [(0, "INR"), (29900, "INR"), (199900, "INR"), (1200, "USD")])

    plans["STANDARD_MONTHLY"].name = "Renamed"
    db.commit()
    seed_plans(db)
    check("an edited name survives a re-seed",
          db.query(pm.SubscriptionPlan).filter_by(code="STANDARD_MONTHLY").one().name == "Renamed")

finish()
