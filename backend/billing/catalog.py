"""The plan catalogue, as data. billing/seed.py inserts any plan whose `code` is missing.

Add a tier by adding an entry. To change a price, add a new code (e.g. STANDARD_MONTHLY_V2) and set the old
row is_active=false in the database: Razorpay plans cannot change price.
Editing a limit or name here does not touch an existing row: change it in the database too.
"""

FREE_PLAN_CODE = "FREE_TRIAL"


def _features(trips: int, max_days: int, messages: int, reset: str, details: bool) -> list:
    return [
        {"feature_key": "trips", "kind": "COUNTER", "limit_value": trips, "reset_period": reset},
        {"feature_key": "trip_max_days", "kind": "CAP", "limit_value": max_days, "reset_period": "NONE"},
        {"feature_key": "chat_messages", "kind": "COUNTER", "limit_value": messages, "reset_period": reset},
        {"feature_key": "place_details", "kind": "FLAG", "enabled": details, "limit_value": None,
         "reset_period": "NONE"},
    ]


PLANS = [
    {"code": FREE_PLAN_CODE, "name": "Free trial", "amount_minor": 0, "currency": "INR",
     "billing_interval": "NONE", "display_order": 0,
     "features": _features(5, 3, 100, "LIFETIME", False)},
    {"code": "STANDARD_MONTHLY", "name": "Standard", "amount_minor": 29900, "currency": "INR",
     "billing_interval": "MONTHLY", "display_order": 10,
     "features": _features(3, 15, 600, "MONTHLY", True)},
    {"code": "STANDARD_ANNUAL", "name": "Standard Annual", "amount_minor": 199900, "currency": "INR",
     "billing_interval": "YEARLY", "display_order": 20,
     "features": _features(3, 15, 600, "MONTHLY", True)},
    {"code": "PRO_MONTHLY", "name": "Pro", "amount_minor": 1200, "currency": "USD",
     "billing_interval": "MONTHLY", "display_order": 30,
     "features": _features(10, 30, 2500, "MONTHLY", True)},
]
