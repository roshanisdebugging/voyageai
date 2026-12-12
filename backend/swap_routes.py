"""HTTP routes for itinerary alternatives / swap / remove / undo (logic: swap_service.py, rules: swap_engine.py)."""
from __future__ import annotations

from typing import Any, Callable, Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

import swap_service as S


class SwapBody(BaseModel):
    activity_id: str      # the option's id from GET .../alternatives


def build_router(get_current_user: Callable, get_db: Callable, limiter: Any, redis_getter: Callable[[], Any]) -> APIRouter:
    router = APIRouter()
    deps = [Depends(limiter)] if limiter is not None else []

    def guard(fn):
        try:
            return fn()
        except S.SwapError as e:
            raise HTTPException(status_code=e.status, detail=e.as_detail())

    @router.get("/api/itinerary/{itinerary_id}/slots/{slot_id}/alternatives", dependencies=deps)
    def get_alternatives(itinerary_id: str, slot_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
        return guard(lambda: S.alternatives(db, user.id, itinerary_id, slot_id))

    @router.post("/api/itinerary/{itinerary_id}/slots/{slot_id}/swap", dependencies=deps)
    def post_swap(itinerary_id: str, slot_id: str, body: SwapBody, user=Depends(get_current_user),
                  db: Session = Depends(get_db)) -> Dict[str, Any]:
        return guard(lambda: S.swap(db, redis_getter(), user.id, itinerary_id, slot_id, body.activity_id))

    @router.delete("/api/itinerary/{itinerary_id}/slots/{slot_id}", dependencies=deps)
    def delete_slot(itinerary_id: str, slot_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
        return guard(lambda: S.remove(db, redis_getter(), user.id, itinerary_id, slot_id))

    @router.post("/api/itinerary/{itinerary_id}/undo", dependencies=deps)
    def post_undo(itinerary_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
        return guard(lambda: S.undo(db, redis_getter(), user.id, itinerary_id))

    return router
