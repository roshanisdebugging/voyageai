"""Places: /api/places/*, /api/place-photo, saved places (also /api/user/saved-places), /api/location/* and the
destination highlights (/api/trips/highlights, /api/trips/{destination}/highlights).

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Header, Depends, Response, Request, Query
from typing import Callable, Optional, List
from sqlalchemy.orm import Session
import json
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel

from database import get_db, SessionLocal
from models import AuthUser
from places import MAP_SEARCH_UNAVAILABLE_MESSAGE, MapSearchUnavailable, search_places
import auth
from restaurant_ranking import explicit_diet, rank_food, rank_food_slots, resolve_diet
from billing import limits
from deps import (
    extract_token_optional,
    get_user_or_guest,
    log_event,
    osm_limiter,
    place_photo_limiter,
    places_limiter,
    resolve_ws_session,
)


def _require_place_details(token: Optional[str]) -> None:
    """Raises PlanLimitError unless the plan includes place details. Guests count as free."""
    if not limits.limits_enabled():
        return
    with SessionLocal() as db:
        session = resolve_ws_session(db, token)
        limits.require(db, session[0].id if session else None, "place_details")


# ── SAVED PLACES (BOOKMARKS) SCHEMAS & ENDPOINTS ──

# ── SAVED PLACES (BOOKMARKS) SCHEMAS & ENDPOINTS ──

class SavePlaceRequest(BaseModel):
    place_id: str
    title: str
    category: Optional[str] = None
    rating: Optional[float] = None
    location_name: Optional[str] = None
    location: Optional[str] = None
    coordinates: Optional[List[float]] = None
    distance_text: Optional[str] = None
    duration_text: Optional[str] = None
    cost_text: Optional[str] = None
    description: Optional[str] = None


def build_places_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    # ── PLACES & GEOCODING ENDPOINTS ──

    @router.post("/api/location/origin-city", dependencies=[Depends(places_limiter)])
    def current_origin_city(payload: dict, current_user: AuthUser = Depends(get_current_user)):
        """The city of the device's position, as a starting-city reference (the wizard's "Use current location" chip).
        Body {lat, lng} (not in the URL, so it isn't in access logs). -> {city: DestinationReference | null}. Not stored."""
        from voice import origin_suggest
        try:
            lat, lng = float(payload.get("lat")), float(payload.get("lng"))
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="lat and lng are required.")
        return {"city": origin_suggest.current_city((lat, lng))}

    @router.get("/api/location/reverse", dependencies=[Depends(places_limiter)])
    async def location_reverse(lat: float, lng: float):
        """Reverse geocode coordinates using Google Geocoding proxy with Redis caching."""
        from services.google_maps_service import reverse_geocode
        return await reverse_geocode(lat, lng)

    @router.get("/api/places/details", dependencies=[Depends(places_limiter)])
    async def places_details(place_id: str, request: Request, authorization: Optional[str] = Header(None)):
        """Place details for the map's details page (Google Places, full fields, cached). Bad IDs -> 404 without a Google call."""
        from services.google_maps_service import GoogleQuotaError, get_place_details, is_valid_place_id
        place_id = (place_id or "").strip()
        if not is_valid_place_id(place_id):
            raise HTTPException(status_code=404, detail="Place details not found.")
        # Before the Google call: a plan without place details never costs one.
        await run_in_threadpool(_require_place_details, extract_token_optional(request, authorization))
        try:
            detail = await get_place_details(place_id, full=True)
        except GoogleQuotaError:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)
        if not detail:
            raise HTTPException(status_code=404, detail="Place details not found.")
        return detail

    @router.get("/api/place-photo", dependencies=[Depends(place_photo_limiter)])
    def place_photo(name: str = Query(""), w: str = Query("800"), sig: str = Query("")):
        """
        One Google place photo, proxied so the API key never reaches the browser. Only photo names this server handed
        out are served: "places/<id>/photos/<ref>" plus an HMAC signature (no open proxy). Width capped at 1600 px.
        Bytes are never stored; the browser may keep them for 1 hour (private).
        """
        import image_service as img
        try:
            data, ctype = img.fetch_place_photo(name, w, sig)
        except img.PhotoNotAllowed:
            raise HTTPException(status_code=400, detail="Invalid photo request.")
        except img.PhotoNotFound:
            raise HTTPException(status_code=404, detail="Photo not found.")
        except img.PhotoUnavailable:
            raise HTTPException(status_code=503, detail="Photo isn't available right now.")
        return Response(content=data, media_type=ctype, headers={
            "Cache-Control": img.PHOTO_CACHE_CONTROL, "X-Content-Type-Options": "nosniff"})

    @router.get("/api/places/search", dependencies=[Depends(osm_limiter)])
    def search_destinations(q: str = ""):
        if not q or len(q.strip()) < 2:
            return []
        log_event("🔍 GET /api/places/search")  # no query text in logs
        try:
            return search_places(q)
        except MapSearchUnavailable:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)

    @router.get("/api/places/nearby", dependencies=[Depends(places_limiter)])
    async def get_nearby_places(
        q: Optional[str] = None,
        category: Optional[str] = "all",
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        lng: Optional[float] = None,
        radius: Optional[int] = 5000,
        trip_id: Optional[str] = None,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db),
    ):
        """Nearby places from Google Places API (New) searchNearby (no other provider, no mock data)."""
        resolved_lng = lng if lng is not None else lon
        if lat is None or resolved_lng is None:
            raise HTTPException(status_code=400, detail="Latitude and Longitude are required.")

        log_event(f"🗺️ GET /api/places/nearby | Cat: {category} | Query: {q} | Coords: ({lat:.4f}, {resolved_lng:.4f})")

        try:
            from services.google_maps_service import search_nearby_places

            place_types = None
            if category and category.lower() != "all":
                cat_l = category.lower()
                if "pharmacy" in cat_l:
                    place_types = ["pharmacy", "drugstore"]
                elif "hospital" in cat_l or "medical" in cat_l:
                    place_types = ["hospital", "doctor"]
                elif "food" in cat_l or "restaurant" in cat_l or "cafe" in cat_l:
                    place_types = ["restaurant", "cafe", "fast_food_restaurant"]
                elif "hotel" in cat_l or "stay" in cat_l:
                    place_types = ["lodging", "hotel"]
                elif "atm" in cat_l or "bank" in cat_l:
                    place_types = ["atm", "bank"]
                elif "police" in cat_l:
                    place_types = ["police"]
                elif "sight" in cat_l or "attraction" in cat_l or "monument" in cat_l:
                    place_types = ["tourist_attraction", "museum", "historical_landmark", "monument"]

            places = await search_nearby_places(lat, resolved_lng, radius=radius or 5000, place_types=place_types)
        
            dietary_query = (not place_types or "restaurant" in place_types) and explicit_diet(q)
            if q and len(q.strip()) >= 2 and not dietary_query:
                clean_q = q.strip().lower()
                places = [
                    p for p in places 
                    if clean_q in p.get("name", "").lower() 
                    or clean_q in p.get("category", "").lower() 
                    or clean_q in (p.get("address") or "").lower()
                ]

            if not place_types or "restaurant" in place_types:
                diet = resolve_diet(current_user.id, trip_id, q, db)
                return rank_food(places, diet) if place_types else rank_food_slots(places, diet)
            return places
        except Exception as e:
            print(f"[NEARBY ENDPOINT ERROR]: {e}", flush=True)
            return []

    # ── TRIP HIGHLIGHTS & ITINERARY ADD ENDPOINTS ──

    @router.get("/api/trips/highlights")
    def get_trip_highlights_query(
        destination: Optional[str] = Query(None),
        lat: Optional[float] = Query(None),
        lng: Optional[float] = Query(None),
        trip_id: Optional[str] = None,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db),
    ):
        try:
            from trips_service import generate_live_destination_highlights
            diet = resolve_diet(current_user.id, trip_id, db=db)
            return generate_live_destination_highlights(destination=destination, lat=lat, lng=lng, diet=diet)
        except Exception as e:
            print(f"[HIGHLIGHTS FETCH FAILED]: {e}", flush=True)
            raise HTTPException(status_code=503, detail="Live highlights are unavailable right now. Please try again in a minute.")

    @router.get("/api/trips/{destination}/highlights")
    def get_trip_highlights_endpoint(
        destination: str,
        lat: Optional[float] = Query(None),
        lng: Optional[float] = Query(None),
        trip_id: Optional[str] = None,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db),
    ):
        try:
            from trips_service import generate_live_destination_highlights
            diet = resolve_diet(current_user.id, trip_id, db=db)
            return generate_live_destination_highlights(destination=destination, lat=lat, lng=lng, diet=diet)
        except Exception as e:
            print(f"[HIGHLIGHTS FETCH FAILED]: {e}", flush=True)
            raise HTTPException(status_code=503, detail="Live highlights are unavailable right now. Please try again in a minute.")

    @router.post("/api/places/save")
    @router.post("/api/user/saved-places")
    def save_place(
        req: SavePlaceRequest,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        from models_db import AuthUserModel

        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required to save places")

        user_id = current_user.id
        # Ensure user exists in auth_users table (e.g., guest sessions) to preserve foreign key integrity
        user_record = db.query(AuthUserModel.id).filter(AuthUserModel.id == user_id).first()
        if not user_record:
            try:
                now_iso = auth.get_current_iso_time()
                guest_record = AuthUserModel(
                    id=user_id,
                    provider="GUEST",
                    provider_user_id=user_id,
                    email=f"{user_id}@guest.voyageai",
                    phone=None,
                    email_verified=False,
                    phone_verified=False,
                    status="GUEST",
                    created_at=now_iso,
                    last_login_at=now_iso
                )
                db.add(guest_record)
                db.commit()
            except Exception as e:
                db.rollback()
                print(f"[SAVED PLACES USER SYNC WARN]: {e}", flush=True)

        import trip_actions
        return trip_actions.save_place(
            db, user_id, place_id=req.place_id, title=req.title, category=req.category, rating=req.rating,
            location_name=req.location_name or req.location or "", distance_text=req.distance_text,
            duration_text=req.duration_text, cost_text=req.cost_text, description=req.description)

    @router.delete("/api/places/save/{place_id}")
    @router.delete("/api/user/saved-places/{place_id}")
    def remove_saved_place(
        place_id: str,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required")

        import trip_actions
        trip_actions.unsave_place(db, current_user.id, place_id)
        return {"status": "removed", "place_id": place_id}

    @router.delete("/api/user/saved-places")
    def remove_saved_place_legacy_body(
        req: SavePlaceRequest,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        return remove_saved_place(req.place_id, current_user, db)

    @router.get("/api/places/saved")
    @router.get("/api/user/saved-places")
    def get_saved_places(
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        if not current_user:
            return []

        from redis_client import redis_conn
        from models_db import SavedPlaceModel

        user_id = current_user.id
        cache_key = f"saved_places:{user_id}"

        # Cache-aside pattern
        try:
            cached = redis_conn.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            print(f"[SAVED PLACES CACHE READ WARN]: {e}", flush=True)

        places = db.query(SavedPlaceModel).filter(
            SavedPlaceModel.user_id == user_id
        ).order_by(SavedPlaceModel.created_at.desc()).all()

        results = []
        for sp in places:
            created_str = sp.created_at.isoformat() if hasattr(sp.created_at, "isoformat") else str(sp.created_at)
            results.append({
                "id": sp.id,
                "place_id": sp.place_id,
                "title": sp.title,
                "category": sp.category,
                "rating": float(sp.rating) if sp.rating is not None else None,
                "location_name": sp.location_name,
                "location": sp.location_name,
                "distance_text": sp.distance_text,
                "duration_text": sp.duration_text,
                "cost_text": sp.cost_text,
                "description": sp.description,
                "created_at": created_str
            })

        try:
            redis_conn.setex(cache_key, 600, json.dumps(results))
        except Exception as e:
            print(f"[SAVED PLACES CACHE WRITE WARN]: {e}", flush=True)

        return results

    @router.get("/api/places/saved/check/{place_id}")
    def check_place_saved(
        place_id: str,
        current_user: AuthUser = Depends(get_user_or_guest),
        db: Session = Depends(get_db)
    ):
        if not current_user:
            return {"is_saved": False}

        from models_db import SavedPlaceModel

        exists = db.query(SavedPlaceModel.id).filter(
            SavedPlaceModel.user_id == current_user.id,
            SavedPlaceModel.place_id == place_id
        ).first()

        return {"is_saved": bool(exists)}

    return router
