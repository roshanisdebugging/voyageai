"""/api/billing/* and the Razorpay webhook receiver.

Mounted in main.py. get_current_user is passed in because it lives in main.py.
"""

import hashlib
import json
import logging
import os
import time
from dataclasses import asdict
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

import database
from billing import limits, razorpay_api, service, status_cache
from database import get_db
from models import AuthUser
from payment_models import WebhookEvent
from task_queue import enqueue_billing_event

logger = logging.getLogger("voyageai.billing")


class PlanRequest(BaseModel):
    plan_code: str


class VerifyRequest(BaseModel):
    razorpay_payment_id: str
    razorpay_subscription_id: str
    razorpay_signature: str


def _run(action, *args):
    try:
        return asdict(action(*args))
    except service.BillingError as err:
        raise HTTPException(status_code=err.status_code, detail=err.message)
    except razorpay_api.RazorpayError as err:
        raise HTTPException(status_code=502, detail=f"Razorpay error: {err.description}")


def build_billing_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter(prefix="/api/billing")

    def paying_user(user: AuthUser = Depends(get_current_user)) -> AuthUser:
        if not service.is_enabled():
            raise HTTPException(status_code=503, detail="Billing isn't available right now")
        if user.status == "GUEST" or user.provider == "GUEST":
            raise HTTPException(status_code=403, detail="Create an account to subscribe")
        return user

    kept: dict = {"until": 0.0, "plans": []}        # the plan list, kept in this process for a short while

    @router.get("/plans")
    def plans(db: Session = Depends(get_db)) -> list:
        ttl = status_cache.catalog_ttl()
        if ttl and kept["until"] > time.monotonic():
            return kept["plans"]
        result = [{"code": p.code, "name": p.name, "amount_minor": p.amount_minor, "currency": p.currency,
                   "billing_interval": p.billing_interval, "price_includes_tax": p.price_includes_tax,
                   "purchasable": bool(p.gateway_plan_id), "features": service.features_of(p)}
                  for p in service.list_plans(db)]
        if ttl:
            kept["until"], kept["plans"] = time.monotonic() + ttl, result
        return result

    @router.get("/status")
    def status(user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
        result = service.get_status(db, user.id)
        result.usage = limits.usage_summary(db, user.id, result)
        return asdict(result)

    @router.post("/subscribe")
    def subscribe(req: PlanRequest, user: AuthUser = Depends(paying_user), db: Session = Depends(get_db)):
        return _run(service.start_subscription, db, user, req.plan_code)

    @router.post("/change-plan")
    def change_plan(req: PlanRequest, user: AuthUser = Depends(paying_user), db: Session = Depends(get_db)):
        return _run(service.schedule_plan_change, db, user, req.plan_code)

    @router.post("/change-plan/cancel")
    def change_plan_cancel(user: AuthUser = Depends(paying_user), db: Session = Depends(get_db)):
        return _run(service.cancel_scheduled_change, db, user)

    @router.post("/verify")
    def verify(req: VerifyRequest, user: AuthUser = Depends(paying_user), db: Session = Depends(get_db)):
        return _run(service.confirm_checkout, db, user, req.razorpay_payment_id,
                    req.razorpay_subscription_id, req.razorpay_signature)

    @router.post("/cancel")
    def cancel(user: AuthUser = Depends(paying_user), db: Session = Depends(get_db)):
        return _run(service.cancel_at_period_end, db, user)

    return router


def _store(event_id: str, payload: dict) -> int | None:
    """Insert into the inbox. None means this event was already received."""
    with database.SessionLocal() as db:
        event = WebhookEvent(gateway_event_id=event_id, event_type=str(payload.get("event"))[:100],
                             payload=payload)
        db.add(event)
        try:
            db.commit()
        except IntegrityError:
            return None
        return event.id


def build_webhook_router() -> APIRouter:
    router = APIRouter()

    @router.post("/api/webhooks/razorpay")
    async def razorpay_webhook(request: Request) -> dict:
        if not os.getenv("RAZORPAY_WEBHOOK_SECRET"):
            raise HTTPException(status_code=503, detail="Webhooks are not configured")
        body = await request.body()                       # the signature is over these exact bytes
        if not razorpay_api.verify_webhook_signature(body, request.headers.get("x-razorpay-signature", "")):
            raise HTTPException(status_code=400, detail="Bad signature")
        try:
            payload = json.loads(body)
            assert isinstance(payload, dict)
        except (ValueError, AssertionError):
            raise HTTPException(status_code=400, detail="Bad payload")
        event_id = (request.headers.get("x-razorpay-event-id") or hashlib.sha256(body).hexdigest())[:150]
        row_id = await run_in_threadpool(_store, event_id, payload)   # a DB error is a 500: Razorpay retries
        if row_id is not None:
            logger.info("Webhook %s received (%s)", payload.get("event"), event_id)
            await run_in_threadpool(enqueue_billing_event, row_id)
        return {"ok": True}

    return router
