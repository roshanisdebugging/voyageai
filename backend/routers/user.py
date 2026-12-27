"""The signed-in user: /api/user/* (onboarding, live location), /api/profile, /api/preferences.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Header, Depends, Request
from typing import Callable, Optional
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import OnboardingRequest, AuthUser
from places import MAP_SEARCH_UNAVAILABLE_MESSAGE, MapSearchUnavailable, search_places
import auth
from deps import (
    _user_location_history,
    extract_token_optional,
    general_limiter,
    get_user_or_guest,
    log_event,
    log_frontend_payload,
    ONBOARDING_COMPLETED_TOTAL,
    osm_limiter,
)


class LocationPayload(BaseModel):
    latitude: float
    longitude: float
    accuracy_meters: Optional[float] = None
    address_name: Optional[str] = None
    source: Optional[str] = "gps"


def build_user_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/user/onboarding", dependencies=[Depends(general_limiter)])
    def update_onboarding(
        req: OnboardingRequest,
        request: Request,
        authorization: Optional[str] = Header(None),
        db: Session = Depends(get_db)
    ):
        token = extract_token_optional(request, authorization)
        if not token and req.token:
            token = req.token.strip()

        if not token:
            log_event("❌ update_onboarding: No authentication token found in cookies, headers, or body")
            raise HTTPException(status_code=401, detail="Authentication token missing")

        try:
            current_user, _, _ = auth.get_session_user(db, token)
        except Exception as err:
            log_event(f"❌ Session user lookup failed: {str(err)}")
            raise HTTPException(status_code=401, detail="Invalid or expired session")

        log_frontend_payload(
            endpoint="POST /api/user/onboarding",
            payload=req.model_dump(exclude={"token"}),
            user_email=current_user.email,
            usage_summary={
                "firstName / lastName": "User profile name saved to PostgreSQL.",
                "travelStyles": "Preferred trip vibes used by AI itinerary generator.",
                "budgetTier": "Spending preference tier used for recommendation filtering."
            }
        )
        try:
            updated_profile, updated_prefs = auth.update_user_onboarding(db, current_user.id, req)
            # Refresh cached session user so subsequent steps avoid DB round-trips.
            try:
                import json
                from redis_client import redis_conn
                if redis_conn and token:
                    redis_conn.setex(
                        auth.session_user_cache_key(token),
                        300,
                        json.dumps({
                            "user": current_user.model_dump(),
                            "profile": (updated_profile.model_dump() if hasattr(updated_profile, "model_dump") else updated_profile),
                            "prefs": (updated_prefs.model_dump() if hasattr(updated_prefs, "model_dump") else updated_prefs),
                        }),
                    )
            except Exception:
                pass
            # Metric: onboarding completed
            try:
                if getattr(req, "onboardingStatus", None) and str(req.onboardingStatus).upper() == "COMPLETED":
                    ONBOARDING_COMPLETED_TOTAL.inc()
            except Exception:
                pass
            return {
                "userProfile": updated_profile,
                "userPreferences": updated_prefs
            }
        except Exception as e:
            log_event(f"❌ Onboarding Update Error: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))

    @router.get("/api/user/preferences", dependencies=[Depends(general_limiter)])
    @router.get("/api/preferences", dependencies=[Depends(general_limiter)])
    def get_user_preferences(
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from models_db import UserPreferencesModel
        prefs = db.query(UserPreferencesModel).filter(UserPreferencesModel.user_id == current_user.id).first()
        if not prefs:
            raise HTTPException(status_code=404, detail="Preferences not found")
        return auth.to_pydantic_user_prefs(prefs)

    @router.get("/api/user/profile", dependencies=[Depends(general_limiter)])
    @router.get("/api/profile", dependencies=[Depends(general_limiter)])
    def get_user_profile(
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from models_db import UserProfileModel
        profile = db.query(UserProfileModel).filter(UserProfileModel.user_id == current_user.id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        return auth.to_pydantic_user_profile(profile)

    @router.post("/api/user/location")
    def update_user_location(
        payload: LocationPayload,
        current_user: AuthUser = Depends(get_user_or_guest)
    ):
        import math
        user_id = current_user.id

        acc = payload.accuracy_meters
        is_accurate = True
        if payload.source == "gps" and acc is not None and acc > 1000:
            is_accurate = False

        # Haversine distance from last known position (meters)
        distance_delta_m = None
        uid_key = user_id
        if uid_key in _user_location_history and len(_user_location_history[uid_key]) > 0:
            last = _user_location_history[uid_key][-1]
            lat1, lon1 = math.radians(last["latitude"]), math.radians(last["longitude"])
            lat2, lon2 = math.radians(payload.latitude), math.radians(payload.longitude)
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
            distance_delta_m = round(6371000 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

        # Store timestamped location entry
        from datetime import datetime, timezone
        entry = {
            "latitude": payload.latitude,
            "longitude": payload.longitude,
            "accuracy_meters": acc,
            "address_name": payload.address_name or "User Location",
            "source": payload.source,
            "is_accurate": is_accurate,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "distance_delta_m": distance_delta_m
        }
        if uid_key not in _user_location_history:
            _user_location_history[uid_key] = []
        _user_location_history[uid_key].append(entry)
        # Keep only last 100 entries per user
        if len(_user_location_history[uid_key]) > 100:
            _user_location_history[uid_key] = _user_location_history[uid_key][-100:]

        delta_str = f" | Delta: {distance_delta_m}m" if distance_delta_m is not None else ""
        log_event(
            f"📍 USER LOCATION RECORDED | User: {user_id or 'Guest'} | "
            f"Coords: ({payload.latitude:.5f}, {payload.longitude:.5f}) | "
            f"Accuracy: {acc if acc is not None else 'N/A'}m | Accurate: {is_accurate} | "
            f"Source: {payload.source} | Address: '{payload.address_name or 'N/A'}'{delta_str}"
        )

        return {
            "status": "success" if is_accurate else "low_accuracy",
            "is_accurate": is_accurate,
            "latitude": payload.latitude,
            "longitude": payload.longitude,
            "accuracy_meters": acc,
            "address_name": payload.address_name or "Captured Location",
            "source": payload.source,
            "distance_delta_m": distance_delta_m,
            "timestamp": entry["timestamp"],
            "message": "Exact location updated successfully" if is_accurate else "GPS accuracy > 1000m (1km). Manual location recommended."
        }

    @router.get("/api/user/location/latest", dependencies=[Depends(general_limiter)])
    def get_latest_user_location(
        current_user: AuthUser = Depends(get_current_user)
    ):
        """Get the most recent location for the authenticated user."""
        history = _user_location_history.get(current_user.id, [])
        if not history:
            return {"status": "no_location", "message": "No location recorded yet."}

        latest = history[-1]
        return {
            "status": "success",
            "location": latest,
            "total_updates": len(history)
        }

    @router.get("/api/user/location/search", dependencies=[Depends(osm_limiter)])
    def search_user_location(query: str = ""):
        if not query or len(query.strip()) < 2:
            return []
        log_event("🔍 GET /api/user/location/search")  # no query text in logs
        try:
            return search_places(query)
        except MapSearchUnavailable:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)

    return router
