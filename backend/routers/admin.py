"""Service routes: /, /api/health, /api/public-config, /api/admin/pool-status, /api/routes/compute.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Depends
from typing import Callable
from sqlalchemy import text
import os
from pydantic import BaseModel

from database import SessionLocal, get_db_pool_status
from models import AuthUser
from deps import DB_POOL_CHECKED_OUT, DB_POOL_OVERFLOW, DB_POOL_SIZE, routes_limiter


class LatLng(BaseModel):
    lat: float
    lng: float


class RouteComputeRequest(BaseModel):
    origin: LatLng
    destination: LatLng
    mode: str = "drive"


ROUTE_UNAVAILABLE_MESSAGE = "The route is currently unavailable"


def build_admin_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.get("/")
    def root():
        return {"app": "VoyageAI OS PostgreSQL API", "status": "online"}

    @router.get("/api/health", include_in_schema=False)
    def health():
        """Docker healthcheck: the database answers a query and Redis answers PING."""
        from redis_client import redis_conn
        try:
            with SessionLocal() as db:
                db.execute(text("SELECT 1"))
            redis_conn.ping()
        except Exception as err:
            raise HTTPException(status_code=503, detail=f"not ready: {type(err).__name__}")
        return {"status": "ok"}

    @router.get("/api/public-config")
    def public_config():
        """What the app needs to know before login. Never a secret: the Maps BROWSER key is a public, referrer-locked
        key served here so it is not baked into the bundle; which features have their keys set (names only)."""
        import demo
        return {
            "demoMode": demo.demo_active(),
            "mapsBrowserKey": (os.getenv("GOOGLE_MAPS_BROWSER_KEY") or "").strip(),
            "features": demo.feature_status(),
        }

    @router.get("/api/admin/pool-status")
    def get_pool_status():
        """
        Returns real-time SQLAlchemy connection pool metrics:
        size, checkedout, and overflow connections.
        """
        status_data = get_db_pool_status()
        try:
            DB_POOL_SIZE.set(status_data.get("size", 0) or 0)
            DB_POOL_CHECKED_OUT.set(status_data.get("checked_out", 0) or 0)
            DB_POOL_OVERFLOW.set(status_data.get("overflow", 0) or 0)
        except Exception:
            pass
        return status_data

    @router.post("/api/routes/compute", dependencies=[Depends(routes_limiter)])
    async def routes_compute(req: RouteComputeRequest, current_user: AuthUser = Depends(get_current_user)):
        """Travel time + route line between two points in India (Google Routes API, cached). Never logs coordinates."""
        from places import in_india
        from services.routes_service import MODES, RouteNotFound, RouteUnavailable, compute_route
        mode = (req.mode or "").strip().lower()
        if mode not in MODES:
            raise HTTPException(status_code=400, detail="mode must be drive, two_wheeler or walk.")
        for p in (req.origin, req.destination):
            if not (-90 <= p.lat <= 90 and -180 <= p.lng <= 180):
                raise HTTPException(status_code=400, detail="Coordinates out of range.")
            if not in_india(p.lat, p.lng):
                raise HTTPException(status_code=400, detail="Routes are available inside India only.")
        try:
            return await compute_route(req.origin.lat, req.origin.lng, req.destination.lat, req.destination.lng, mode,
                                       user_id=current_user.id)
        except RouteUnavailable:
            raise HTTPException(status_code=503, detail=ROUTE_UNAVAILABLE_MESSAGE)
        except RouteNotFound:
            raise HTTPException(status_code=404, detail="No route found between these places.")

    return router
