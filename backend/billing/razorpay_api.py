"""The few Razorpay REST calls billing needs, and the two signature checks.

Keys are read from the environment on each call. Secrets are never logged.
"""

import hashlib
import hmac
import os
from datetime import datetime

import httpx

BASE_URL = "https://api.razorpay.com/v1"
TIMEOUT_S = 15.0


class RazorpayError(Exception):
    def __init__(self, code: str, description: str):
        super().__init__(f"{code}: {description}")
        self.code = code
        self.description = description


def _request(method: str, path: str, body: dict | None = None) -> dict:
    key_id = os.getenv("RAZORPAY_KEY_ID", "")
    secret = os.getenv("RAZORPAY_KEY_SECRET", "")
    if not (key_id and secret):
        raise RazorpayError("NOT_CONFIGURED", "Razorpay keys are not set")
    try:
        response = httpx.request(method, BASE_URL + path, json=body, auth=(key_id, secret), timeout=TIMEOUT_S)
        data = response.json()
    except (httpx.HTTPError, ValueError) as err:
        raise RazorpayError("NETWORK_ERROR", f"Could not reach Razorpay ({type(err).__name__})") from err
    if response.status_code >= 400:
        error = data.get("error") or {}
        raise RazorpayError(error.get("code") or f"HTTP_{response.status_code}",
                            error.get("description") or "Razorpay rejected the request")
    return data


def create_plan(plan) -> str:
    data = _request("POST", "/plans", {
        "period": {"MONTHLY": "monthly", "YEARLY": "yearly"}[plan.billing_interval],
        "interval": 1,
        "item": {"name": plan.name, "amount": plan.amount_minor, "currency": plan.currency},
        "notes": {"plan_code": plan.code},
    })
    return data["id"]


def create_subscription(gateway_plan_id: str, total_count: int, notes: dict,
                        start_at: datetime | None = None) -> dict:
    body = {"plan_id": gateway_plan_id, "total_count": total_count, "quantity": 1,
            "customer_notify": 1, "notes": notes}
    if start_at is not None:
        body["start_at"] = int(start_at.timestamp())
    return _request("POST", "/subscriptions", body)


def fetch_subscription(gateway_subscription_id: str) -> dict:
    return _request("GET", f"/subscriptions/{gateway_subscription_id}")


def fetch_invoice(gateway_invoice_id: str) -> dict:
    return _request("GET", f"/invoices/{gateway_invoice_id}")


def cancel_subscription(gateway_subscription_id: str, at_cycle_end: bool) -> dict:
    return _request("POST", f"/subscriptions/{gateway_subscription_id}/cancel",
                    {"cancel_at_cycle_end": 1 if at_cycle_end else 0})


def _matches(secret: str, message: bytes, signature: str) -> bool:
    if not (secret and signature):
        return False
    expected = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode(), signature.encode())


def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
    return _matches(os.getenv("RAZORPAY_WEBHOOK_SECRET", ""), raw_body, signature)


def verify_checkout_signature(payment_id: str, subscription_id: str, signature: str) -> bool:
    return _matches(os.getenv("RAZORPAY_KEY_SECRET", ""), f"{payment_id}|{subscription_id}".encode(), signature)
