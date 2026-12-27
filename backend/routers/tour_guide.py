"""Tour guide: /api/tour-guide/*, and /api/chat*, which are aliases of the same chat handlers.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, Depends, Request
from typing import Callable, Optional, List
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel

from database import get_db, SessionLocal
from models import AuthUser
from restaurant_ranking import resolve_diet
from billing import limits
from tour_guide_service import rank_places, get_or_create_session, check_proactive_alert
from deps import general_limiter, get_current_user_or_guest, get_user_or_guest, log_event, osm_limiter


# ── TOUR GUIDE CONCIERGE REST ENDPOINTS ──

class HistoryItem(BaseModel):
    role: str
    content: str


class TourGuideChatRequest(BaseModel):
    message: str
    mode: Optional[str] = "local"
    trip_id: Optional[str] = None
    destination_name: Optional[str] = None
    place_id: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    recent_history: Optional[List[HistoryItem]] = []


def _gate_chat_message(user_id: str) -> None:
    """chat_message_gate with its own session, for a route that holds none."""
    with SessionLocal() as db:
        limits.chat_message_gate(db, user_id)


class TourGuideVisitRequest(BaseModel):
    place_id: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


def build_tour_guide_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/tour-guide/chat")
    @router.post("/api/chat")
    def chat_with_concierge(
        payload: TourGuideChatRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from tour_guide_service import process_concierge_message
        eff_lat = payload.lat if payload.lat is not None else payload.latitude
        eff_lng = payload.lng if payload.lng is not None else payload.longitude
        recent_hist_dicts = [h.dict() for h in (payload.recent_history or [])]
        limits.chat_message_gate(db, current_user.id)
        return process_concierge_message(
            user_id=current_user.id,
            message=payload.message,
            mode=payload.mode or "local",
            trip_id=payload.trip_id,
            destination_name=payload.destination_name,
            lat=eff_lat if (payload.mode or "local") == "local" else None,
            lng=eff_lng if (payload.mode or "local") == "local" else None,
            recent_history=recent_hist_dicts,
            db=db,
            # Place lookups ("nearest hospital") use the device location in Trip mode too; the prompt's anchor doesn't.
            device_lat=eff_lat,
            device_lng=eff_lng,
        )

    @router.post("/api/tour-guide/chat/stream")
    async def chat_with_concierge_stream(
        payload: TourGuideChatRequest,
        request: Request,
        current_user: AuthUser = Depends(get_current_user),
    ):
        """Same body, login and limits as /api/tour-guide/chat, answered as Server-Sent Events:
        start -> token* -> done (reply, chips, card, mode, gate, grounded, provider, error), or error."""
        from fastapi.responses import StreamingResponse
        from tour_guide_service import stream_concierge_events
        mode = payload.mode or "local"
        eff_lat = payload.lat if payload.lat is not None else payload.latitude
        eff_lng = payload.lng if payload.lng is not None else payload.longitude
        # Before the first byte, so a refusal is an ordinary 429 or 402 and not a broken stream.
        await run_in_threadpool(_gate_chat_message, current_user.id)
        events = stream_concierge_events(
            user_id=current_user.id,
            message=payload.message,
            mode=mode,
            trip_id=payload.trip_id,
            destination_name=payload.destination_name,
            lat=eff_lat if mode == "local" else None,
            lng=eff_lng if mode == "local" else None,
            recent_history=[h.dict() for h in (payload.recent_history or [])],
            is_disconnected=request.is_disconnected,
            device_lat=eff_lat,
            device_lng=eff_lng,
        )
        return StreamingResponse(events, media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @router.get("/api/tour-guide/history", dependencies=[Depends(general_limiter)])
    @router.get("/api/chat/history", dependencies=[Depends(general_limiter)])
    def get_tour_guide_history(
        trip_id: Optional[str] = None,
        limit: int = 100,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from tour_guide_service import fetch_chat_history
        clean_trip_id = None
        if trip_id and str(trip_id).strip().lower() not in ("null", "undefined", "none", ""):
            clean_trip_id = str(trip_id).strip()
        return fetch_chat_history(user_id=current_user.id, trip_id=clean_trip_id, limit=limit, db=db)

    @router.get("/api/tour-guide/nearby", dependencies=[Depends(osm_limiter)])
    async def tour_guide_nearby(
        lat: float,
        lng: float,
        radius: int = 5000,
        trip_id: Optional[str] = None,
        who=Depends(get_current_user_or_guest),
        db: Session = Depends(get_db),
    ):
        """Discover nearby POIs within radius using Google Places Platform proxy with Redis caching."""
        radius = min(radius, 5000)

        current_user, _profile, saved_prefs, _signed_in = who
        user_id = current_user.id
        user_prefs = None
        if saved_prefs:       # already loaded with the session; a guest has none
            user_prefs = {
                "activityInterests": saved_prefs.activityInterests or [],
                "travelStyles": saved_prefs.travelStyles or [],
            }

        log_event(f"TOUR GUIDE NEARBY | User: {user_id} | Center: ({lat:.4f}, {lng:.4f}) | Radius: {radius}m")

        # Primary & ONLY: Google Places Platform
        from services.google_maps_service import search_nearby_places
        raw_places = await search_nearby_places(lat, lng, radius)

        user_prefs = {**(user_prefs or {}), "diet": resolve_diet(user_id, trip_id, db=db)}
        ranked = rank_places(raw_places, user_prefs, limit=10)

        # Update session
        session = get_or_create_session(user_id)
        session["nearby_places"] = ranked
        session["last_nearby_lat"] = lat
        session["last_nearby_lng"] = lng
        session["last_nearby_refresh"] = __import__("time").time()

        # Check proactive alert
        alert_place = check_proactive_alert(session, lat, lng, ranked)

        return {
            "places": ranked,
            "center": {"latitude": lat, "longitude": lng},
            "radius_m": radius,
            "count": len(ranked),
            "total_raw": len(raw_places),
            "proactive_alert": alert_place
        }

    @router.post("/api/tour-guide/visit", dependencies=[Depends(general_limiter)])
    def tour_guide_visit(
        req: TourGuideVisitRequest,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        """Set the current place focus for the tour guide session."""
        user_id = current_user.id
        session = get_or_create_session(user_id)
        session["current_place_id"] = req.place_id

        place_context = None
        for p in session.get("nearby_places", []):
            if p["id"] == req.place_id:
                place_context = p
                break

        log_event(f"TOUR GUIDE VISIT | User: {user_id} | Focused on: {place_context.get('name') if place_context else req.place_id}")

        return {
            "status": "focused",
            "place": place_context,
            "session_messages": len(session.get("messages", []))
        }

    @router.get("/api/tour-guide/session", dependencies=[Depends(general_limiter)])
    def tour_guide_session(
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        """Get current tour guide session state."""
        user_id = current_user.id
        session = get_or_create_session(user_id)
        return {
            "currentPlaceId": session.get("current_place_id"),
            "messageCount": len(session.get("messages", [])),
            "nearbyCount": len(session.get("nearby_places", [])),
            "autoGuideEnabled": session.get("auto_guide_enabled", False),
            "lastNearbyRefresh": session.get("last_nearby_refresh", 0)
        }

    return router
