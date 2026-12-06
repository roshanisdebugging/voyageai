"""Turns a failed or stopped subscription into a message the user can act on."""

# Keys are Razorpay `error_reason` values (preferred) as sent on payment.failed.
REASONS = {
    "insufficient_funds": "insufficient balance in your account",
    "card_expired": "your card has expired",
    "payment_cancelled": "the payment was cancelled",
    "payment_timed_out": "the payment timed out",
    "card_declined": "your bank declined the card",
    "transaction_limit_exceeded": "the amount is over your bank's transaction limit",
    "debit_instrument_blocked": "your card or account is blocked",
    "authentication_failed": "the bank could not verify the payment",
}

AGAIN = "Subscribe again to continue."


def user_message(code: str | None, description: str | None, end_reason: str) -> str:
    if end_reason == "MANDATE_PAUSED":
        return f"Your plan stopped because AutoPay was paused in your UPI app. {AGAIN}"
    if end_reason == "MANDATE_CANCELLED":
        return f"Your plan stopped because the AutoPay mandate was cancelled by you or your bank. {AGAIN}"
    reason = REASONS.get((code or "").lower())
    if reason:
        return f"Your renewal payment failed: {reason}. {AGAIN}"
    if description:
        return f"Your renewal payment failed: {description.rstrip('. ')}. {AGAIN}"
    return f"Your renewal payment failed and your bank did not give a reason. {AGAIN}"
