"""Trip budget, rebalance and expenses (/api/trips/{trip_id}/budget*, /expenses) and /api/budget/check.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import Callable, Optional
from sqlalchemy.orm import Session
import uuid
from datetime import datetime

from database import get_db
from models import AuthUser
from models_package import TripExpenseModel
from deps import ai_limiter, general_limiter, log_event, verify_trip_ownership


def _rebalance_rest(call):
    """Runs a Budget AI call for a REST route and maps its errors (same codes as the WS frames)."""
    import budget_rebalance
    try:
        return call()
    except budget_rebalance.StaleProposal as err:
        raise HTTPException(status_code=409, detail=str(err))
    except budget_rebalance.ProposalExpired as err:
        raise HTTPException(status_code=410, detail=str(err))
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))


def build_budget_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/trips/{trip_id}/budget/rebalance", dependencies=[Depends(ai_limiter)])
    def budget_rebalance_propose_endpoint(
        trip_id: str,
        payload: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        """REST fallback of WS trips:budget_rebalance_propose (Budget AI preview; nothing is saved)."""
        import trip_actions
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        return _rebalance_rest(lambda: trip_actions.budget_rebalance_propose(db, current_user.id, trip_id, (payload or {}).get("amount")))

    @router.post("/api/trips/{trip_id}/budget/rebalance/undo", dependencies=[Depends(general_limiter)])
    def budget_rebalance_undo_endpoint(
        trip_id: str,
        payload: Optional[dict] = None,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        import trip_actions
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        return _rebalance_rest(lambda: trip_actions.budget_rebalance_undo(db, current_user.id, trip_id, (payload or {}).get("undoId")))

    @router.get("/api/trips/{trip_id}/budget/rebalance/status", dependencies=[Depends(general_limiter)])
    def budget_rebalance_status_endpoint(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        import trip_actions
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        return _rebalance_rest(lambda: trip_actions.budget_rebalance_status(db, current_user.id, trip_id))

    @router.post("/api/trips/{trip_id}/budget/rebalance/{proposal_id}/apply", dependencies=[Depends(general_limiter)])
    def budget_rebalance_apply_endpoint(
        trip_id: str,
        proposal_id: str,
        payload: Optional[dict] = None,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        """proposal_id "none" = save the budget only (body: amount)."""
        import trip_actions
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        p = payload or {}
        pid = None if proposal_id in ("none", "null", "-") else proposal_id
        return _rebalance_rest(lambda: trip_actions.budget_rebalance_apply(db, current_user.id, trip_id, pid, p.get("changeIds"), p.get("amount")))

    @router.put("/api/trips/{trip_id}/budget", dependencies=[Depends(general_limiter)])
    @router.post("/api/trips/{trip_id}/budget", dependencies=[Depends(general_limiter)])
    def set_trip_budget_endpoint(
        trip_id: str,
        payload: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        """REST fallback of WS trips:set_budget (the itinerary page's "Set budget")."""
        import trip_actions
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        try:
            return trip_actions.set_trip_budget(db, current_user.id, trip_id, (payload or {}).get("amount"))
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err))

    @router.post("/api/budget/check", dependencies=[Depends(general_limiter)])
    def check_budget_endpoint(
        payload: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        """Is this budget realistic? (budget_guard) Before a trip is made (the wizard) or a budget is set. Reads only.
        Body: {amount, tripId} for a saved trip, or {amount, days, adults, children, origin?, destination?} where origin /
        destination are {latitude, longitude}. -> {verdict, ok, message, floor, comfortableMin, ceiling, suggestedAmount}."""
        import budget_guard
        body = payload or {}
        if body.get("tripId"):
            trip = verify_trip_ownership(str(body["tripId"]), current_user.id, db)
            return budget_guard.assess_for_trip(db, trip, body.get("amount"))

        def _count(key: str, low: int, high: int, default: int) -> int:
            try:
                return min(high, max(low, int(body.get(key, default))))
            except (TypeError, ValueError):
                return default
        return budget_guard.assess_budget(body.get("amount"), _count("days", 1, 30, 1), _count("adults", 1, 20, 1),
                                          _count("children", 0, 20, 0), body.get("origin"), body.get("destination"))

    @router.post("/api/trips/{trip_id}/expenses", status_code=status.HTTP_201_CREATED, dependencies=[Depends(general_limiter)])
    def create_trip_expense(
        trip_id: str,
        expense_data: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        expense_id = f"exp_{uuid.uuid4().hex[:12]}"
        now = datetime.utcnow().isoformat() + "Z"

        category_val = expense_data.get("category", "Other")
        if category_val not in ["Transport", "Hotel", "Food", "Activities", "Shopping", "Other"]:
            category_val = "Other"

        paid_by_val = expense_data.get("paidBy")
        if not paid_by_val:
            from models_db import UserProfileModel
            prof = db.query(UserProfileModel).filter(UserProfileModel.user_id == current_user.id).first()
            if prof and prof.first_name:
                paid_by_val = f"{prof.first_name} {prof.last_name or ''}".strip()
            else:
                paid_by_val = getattr(current_user, "email", "Me") or "Me"

        new_expense = TripExpenseModel(
            id=expense_id,
            trip_id=trip_id,
            activity_id=expense_data.get("activityId"),
            title=expense_data.get("title", "Expense"),
            amount=float(expense_data.get("amount", 0.0)),
            category=category_val,
            paid_by=paid_by_val,
            is_split=bool(expense_data.get("isSplit", False)),
            created_at=now
        )
        db.add(new_expense)
        db.commit()
        log_event(f"💸 Persisted expense for trip {trip_id}: {new_expense.title} - ₹{new_expense.amount} (ID: {expense_id})")

        return {
            "id": new_expense.id,
            "tripId": new_expense.trip_id,
            "activityId": new_expense.activity_id,
            "title": new_expense.title,
            "amount": new_expense.amount,
            "category": new_expense.category,
            "paidBy": new_expense.paid_by,
            "isSplit": new_expense.is_split,
            "createdAt": new_expense.created_at
        }

    @router.get("/api/trips/{trip_id}/expenses", dependencies=[Depends(general_limiter)])
    def get_trip_expenses(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        expenses = db.query(TripExpenseModel).filter(TripExpenseModel.trip_id == trip_id).order_by(TripExpenseModel.created_at.desc()).all()
        return [
            {
                "id": e.id,
                "tripId": e.trip_id,
                "activityId": e.activity_id,
                "title": e.title,
                "amount": e.amount,
                "category": e.category,
                "paidBy": e.paid_by,
                "isSplit": e.is_split,
                "createdAt": e.created_at
            }
            for e in expenses
        ]

    return router
