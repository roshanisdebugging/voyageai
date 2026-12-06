"""Failure messages. Run from backend/: python -m tests.test_billing_failures"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from billing.failures import REASONS, user_message  # noqa: E402

failed = 0


def check(name, cond):
    global failed
    print(("PASS " if cond else "FAIL ") + name)
    failed += not cond


for code, text in REASONS.items():
    check(code, text in user_message(code, "raw", "PAYMENT_FAILED"))
check("unknown code uses Razorpay's description",
      user_message("x", "Bank is down.", "PAYMENT_FAILED")
      == "Your renewal payment failed: Bank is down. Subscribe again to continue.")
check("no reason at all", "did not give a reason" in user_message(None, None, "PAYMENT_FAILED"))
check("paused mandate", "paused in your UPI app" in user_message(None, None, "MANDATE_PAUSED"))
check("cancelled mandate", "mandate was cancelled" in user_message(None, None, "MANDATE_CANCELLED"))
print(f"\n{failed} failed")
sys.exit(1 if failed else 0)
