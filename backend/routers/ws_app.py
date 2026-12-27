"""WebSockets: /ws, /ws/app, /ws/tour-app (the app's main transport) and /ws/location.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.encoders import jsonable_encoder
from typing import Callable, Optional, Dict, Any
from sqlalchemy.orm import Session
import uuid
from starlette.concurrency import run_in_threadpool

from database import SessionLocal
from models import LoginRequest, OnboardingRequest, AuthUser
from models_trip import TripModel
from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
from models_package import TripStayModel, TripTransportModel, TripExpenseModel
from places import (
    MAP_SEARCH_UNAVAILABLE_MESSAGE,
    MapSearchUnavailable,
    resolve_place,
    search_places,
    suggest_places,
    search_nearby_restaurants,
)
import auth
from restaurant_ranking import resolve_diet
from trip_lifecycle import create_trip_for_user, serialize_trip, close_finished_trips, activities_by_day
from ownership import find_owned_trip, latest_owned_trip
from itinerary_service import optimize_day_flow_service, weather_replan_service, execute_refinement_actions_service
from trip_area import PlaceOutsideTripArea
from billing import limits
import open_places
from rate_limiter import (
    cache_user_session,
    invalidate_cached_session,
    check_ws_rate_limit,
    client_ip_from,
    normalize_ip,
)
from deps import (
    _user_location_history,
    COOKIE_NAME,
    log_event,
    raise_if_trip_failed,
    resolve_ws_session,
    SWAP_HOURS_DOWN,
)


def _trip_owner_id(trip_id: str) -> Optional[str]:
    with SessionLocal() as db:
        trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
        return trip.user_id if trip else None


async def broadcast_trip_update_to_clients(trip_id: str, payload: dict):
    """Called for each Redis Pub/Sub trip event. Only the trip owner's sockets are notified."""
    try:
        routed_owner = payload.pop("_ownerId", None)          # a deleted (failed) new trip: no row to look up
        owner_id = await run_in_threadpool(_trip_owner_id, trip_id) or routed_owner
        if not owner_id:
            return
        await connection_registry.push_to_user(owner_id, payload.get("type", "ITINERARY_READY"), payload)
    except Exception as e:
        print(f"[WS BROADCAST ERROR] Failed to push trip update: {e}", flush=True)


def extract_ws_token(websocket: WebSocket, data: Optional[dict] = None) -> Optional[str]:
    # 1. Extract from WebSocket cookie
    token = websocket.cookies.get(COOKIE_NAME)
    if not token and "cookie" in websocket.headers:
        cookie_hdr = websocket.headers.get("cookie", "")
        for part in cookie_hdr.split(";"):
            part = part.strip()
            if part.startswith(f"{COOKIE_NAME}="):
                token = part.split("=", 1)[1]
                break
    # 2. Extract from WebSocket headers
    if not token:
        auth_hdr = websocket.headers.get("authorization") or websocket.headers.get("x-auth-token")
        if auth_hdr:
            auth_hdr = auth_hdr.strip()
            if auth_hdr.lower().startswith("bearer "):
                token = auth_hdr[7:].strip()
            else:
                token = auth_hdr
    # 3. Fallback to payload data
    if not token and data and isinstance(data, dict):
        token = data.get("token")
        if not token and isinstance(data.get("payload"), dict):
            token = data["payload"].get("token")
    # 4. Fallback to query params
    if not token and hasattr(websocket, "query_params"):
        token = websocket.query_params.get("token")
    return token


# ── WEBSOCKET REALTIME LOCATION INFRASTRUCTURE ──

class LocationConnectionManager:
    """Manages active WebSockets by user_id and trip_id for live streaming and broadcasting."""
    def __init__(self):
        self.active_user_connections: Dict[str, set] = {}
        self.active_trip_connections: Dict[str, set] = {}

    async def connect(self, websocket: WebSocket, user_id: str, trip_id: Optional[str]):
        await websocket.accept()
        if user_id not in self.active_user_connections:
            self.active_user_connections[user_id] = set()
        self.active_user_connections[user_id].add(websocket)

        if trip_id:
            if trip_id not in self.active_trip_connections:
                self.active_trip_connections[trip_id] = set()
            self.active_trip_connections[trip_id].add(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str, trip_id: Optional[str]):
        if user_id in self.active_user_connections:
            self.active_user_connections[user_id].discard(websocket)
            if not self.active_user_connections[user_id]:
                del self.active_user_connections[user_id]

        if trip_id and trip_id in self.active_trip_connections:
            self.active_trip_connections[trip_id].discard(websocket)
            if not self.active_trip_connections[trip_id]:
                del self.active_trip_connections[trip_id]

    async def broadcast_to_trip(self, trip_id: str, message: dict, sender_ws: WebSocket):
        if trip_id in self.active_trip_connections:
            for connection in list(self.active_trip_connections[trip_id]):
                if connection != sender_ws:
                    try:
                        await connection.send_json(message)
                    except Exception:
                        pass


location_manager = LocationConnectionManager()


# ── UNIFIED WEBSOCKET ACTION DISPATCHER ──

# WebSocket actions anyone may call without logging in.
WS_PUBLIC_ACTIONS = {
    "auth:login", "auth:session", "auth:logout",
    "location:update", "location:latest", "location:search",
    "places:search", "places:suggest", "places:resolve", "places:nearby",
    "tour_guide:get_nearby", "tour_guide:visit",
}


# Actions on one trip. The trip is checked against the logged-in user before the action runs.
WS_TRIP_ACTIONS = {
    "trips:delete", "trips:get_itinerary",
    "trips:get_stays", "trips:add_stay",
    "trips:get_transports", "trips:add_transport",
    "trips:get_expenses", "trips:add_expense",
    "trips:weather_replan", "trips:optimize_day",
    "trips:budget_rebalance_propose", "trips:budget_rebalance_apply", "trips:budget_rebalance_undo", "trips:budget_rebalance_status",
    "trips:refine", "trips:regenerate_itinerary", "trips:swap_activity",
    "trips:set_activity_done", "trips:set_budget",
    # Booking stage 2 (questions only, nothing saved or sent): booking_flow.SCREEN_ACTIONS
    "booking:get", "booking:start", "booking:answer", "booking:back", "booking:cancel", "booking:request",
}


# (bucket, requests per minute) per action. Anything not listed uses "general".
WS_RATE_LIMITS = {
    "auth:login": ("login", 5),
    "tts:synthesize": ("tts", 15),
    "trips:create": ("ai_trip", 10),
    "trips:regenerate_itinerary": ("ai_trip", 10),
    "trips:refine": ("ai_trip", 10),
    "trips:optimize_day": ("ai_trip", 10),
    "trips:budget_rebalance_propose": ("ai_trip", 10),
    "trips:weather_replan": ("ai_trip", 10),
}
WS_GENERAL_LIMIT = ("general", 120)


async def process_ws_action(
    reqname: str,
    data: dict,
    db: Session,
    websocket: WebSocket,
    session=None,
    guest_key: str = "guest",
) -> Any:
    from datetime import datetime, timezone

    user = session[0] if session else None

    if reqname not in WS_PUBLIC_ACTIONS and not user:
        raise PermissionError("Authentication required. Please log in.")

    if reqname in WS_TRIP_ACTIONS:
        trip = find_owned_trip(db, data.get("trip_id") or data.get("tripId"), user.id)
        if not trip:
            raise LookupError("Trip not found")
        data = {**data, "trip_id": trip.id, "tripId": trip.id}

    # 1. Auth Actions
    if reqname == "auth:login":
        req = LoginRequest(**data)
        token, auth_user, user_profile, user_prefs = auth.authenticate_user(db, req)
        await cache_user_session(token, auth_user.id)
        return {
            "token": token,
            "authUser": auth_user,
            "userProfile": user_profile,
            "userPreferences": user_prefs
        }

    elif reqname == "auth:session":
        if not session:
            return {"authUser": None, "userProfile": None, "userPreferences": None}
        auth_user, user_profile, user_prefs = session
        return {
            "authUser": auth_user,
            "userProfile": user_profile,
            "userPreferences": user_prefs
        }

    elif reqname == "auth:logout":
        token = extract_ws_token(websocket, data)
        if token:
            auth.logout_user(db, token)
            await invalidate_cached_session(token)
        return {"message": "Logged out successfully"}

    elif reqname == "auth:onboarding":
        onb_req = OnboardingRequest(**data)
        profile, prefs = auth.update_user_onboarding(db, user.id, onb_req)
        return {
            "authUser": user,
            "userProfile": profile,
            "userPreferences": prefs
        }

    # 2. Location & Places Actions
    elif reqname == "location:update":
        location_key = user.id if user else guest_key
        entry = {
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "accuracy_meters": data.get("accuracy_meters") or data.get("accuracy"),
            "address_name": data.get("address_name") or "Live Position",
            "source": data.get("source", "gps"),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        history = _user_location_history.setdefault(location_key, [])
        history.append(entry)
        del history[:-100]
        return {"status": "success", "location": entry}

    elif reqname == "location:latest":
        history = _user_location_history.get(user.id if user else guest_key, [])
        return {"status": "success", "location": history[-1] if history else None}

    elif reqname in ("location:search", "places:search"):
        q = data.get("query") or data.get("q") or ""
        if not q.strip():
            return []
        try:
            return await run_in_threadpool(search_places, q)
        except MapSearchUnavailable:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)

    elif reqname == "places:suggest":
        # Typing: autocomplete only (3+ characters), no Place Details.
        q = data.get("query") or data.get("q") or ""
        try:
            return await run_in_threadpool(suggest_places, q)
        except MapSearchUnavailable:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)

    elif reqname == "places:resolve":
        # The suggestion the user picked: one Place Details call for that place only.
        try:
            place = await run_in_threadpool(resolve_place, str(data.get("place_id") or data.get("placeId") or ""))
        except MapSearchUnavailable:
            raise HTTPException(status_code=503, detail=MAP_SEARCH_UNAVAILABLE_MESSAGE)
        if not place:
            raise HTTPException(status_code=404, detail="Place not found.")
        return place

    elif reqname == "places:nearby":
        q = data.get("query") or data.get("q") or ""
        lat = data.get("lat") or data.get("latitude")
        lon = data.get("lon") or data.get("lng") or data.get("longitude")
        diet = resolve_diet(user.id if user else None, data.get("tripId") or data.get("trip_id"), q, db)
        return await run_in_threadpool(search_nearby_restaurants, q, lat, lon, diet)

    # 3. Tour Guide Actions
    elif reqname == "tour_guide:get_nearby":
        from tour_guide_service import (
            search_nearby_pois, rank_places, get_or_create_session, check_proactive_alert
        )
        raw_lat = data.get("lat") or data.get("latitude")
        raw_lng = data.get("lng") or data.get("longitude")
        if raw_lat is None or raw_lng is None:
            return {"places": []}
        lat = float(raw_lat)
        lng = float(raw_lng)
        radius = min(int(data.get("radius") or data.get("radius_m") or 5000), 5000)

        user_prefs = None
        if session and session[2]:
            user_prefs = {
                "activityInterests": session[2].activityInterests or [],
                "travelStyles": session[2].travelStyles or [],
            }

        user_prefs = {**(user_prefs or {}), "diet": resolve_diet(
            user.id if user else None, data.get("tripId") or data.get("trip_id"), db=db)}
        raw_places = await run_in_threadpool(search_nearby_pois, lat, lng, radius_m=radius, category="all")
        ranked = rank_places(raw_places, user_prefs, limit=10)

        guide_session = get_or_create_session(user.id if user else guest_key)
        guide_session["nearby_places"] = ranked
        guide_session["last_nearby_lat"] = lat
        guide_session["last_nearby_lng"] = lng
        guide_session["last_nearby_refresh"] = __import__("time").time()

        alert_place = check_proactive_alert(guide_session, lat, lng, ranked)

        return {
            "places": ranked,
            "center": {"latitude": lat, "longitude": lng},
            "radius_m": radius,
            "count": len(ranked),
            "total_raw": len(raw_places),
            "proactive_alert": alert_place
        }

    elif reqname in ("tour_guide:chat", "ai:concierge", "concierge:chat"):
        from tour_guide_service import process_concierge_message

        target_mode = data.get("mode") or "local"
        target_trip_id = data.get("trip_id") or data.get("tripId")
        user_msg = data.get("message") or data.get("user_message") or data.get("query") or ""
        dest_name = data.get("destination_name") or data.get("destinationName") or data.get("destination")
        lat = data.get("latitude") or data.get("lat")
        lng = data.get("longitude") or data.get("lng")

        await run_in_threadpool(limits.chat_message_gate, db, user.id)

        if target_trip_id or target_mode == "trip":
            trip_model = (
                find_owned_trip(db, target_trip_id, user.id) if target_trip_id
                else latest_owned_trip(db, user.id)
            )
            target_trip_id = trip_model.id if trip_model else None
            if trip_model and not dest_name:
                dest = trip_model.destination
                dest_name = (dest.get("name") if isinstance(dest, dict) else None) or trip_model.title

        res = await run_in_threadpool(
            process_concierge_message,
            user_id=user.id,
            message=user_msg,
            mode=target_mode,
            trip_id=target_trip_id,
            destination_name=dest_name,
            lat=lat if target_mode == "local" else None,
            lng=lng if target_mode == "local" else None,
            db=db,
            device_lat=lat,
            device_lng=lng,
        )

        return {
            "reply": res.get("reply", ""),
            "chips": res.get("chips", []),
            "card": res.get("card"),
            "mode": target_mode,
            "trip_id": target_trip_id,
            "error": res.get("error"),
            "provider": res.get("provider"),
            "grounded": bool(res.get("grounded")),
            "places": res.get("places") or [],
            "emergency": bool(res.get("emergency")),
            "needs_location": bool(res.get("needs_location")),
            "source": "websocket"
        }

    elif reqname == "tour_guide:visit":
        from tour_guide_service import get_or_create_session
        place_id = data.get("place_id")
        guide_session = get_or_create_session(user.id if user else guest_key)
        guide_session["current_place_id"] = place_id
        return {"status": "success", "current_place_id": place_id}

    elif reqname == "tts:synthesize":
        from tts_service import synthesize_speech_sarvam
        text = (data.get("text") or "")[:5000]   # size guard; tts_service trims at a sentence boundary
        lang = data.get("target_language_code", "hi-IN")
        speaker = data.get("speaker", "meera")
        audio_b64 = await run_in_threadpool(
            synthesize_speech_sarvam,
            text=text,
            target_language_code=lang,
            speaker=speaker,
            poi_id=data.get("poi_id"),
            max_chars=2000,   # tour-guide narration
        )
        return {"audio_base64": audio_b64, "speaker": speaker, "language": lang}

    # 4. Trip Domain Actions
    elif reqname == "trips:list":
        db_trips = db.query(TripModel).filter(TripModel.user_id == user.id).all()
        close_finished_trips(db, db_trips)
        return [serialize_trip(t, db) for t in db_trips]

    elif reqname == "trips:create":
        auth_user, user_profile, user_prefs = session
        return await run_in_threadpool(create_trip_for_user, db, auth_user, user_profile, user_prefs, data)

    elif reqname == "trips:delete":
        trip_id = data["trip_id"]
        itineraries = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id).all()
        for itin in itineraries:
            days = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).all()
            for day in days:
                db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == day.id).delete()
            db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).delete()
        db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id).delete()
        db.query(TripStayModel).filter(TripStayModel.trip_id == trip_id).delete()
        db.query(TripTransportModel).filter(TripTransportModel.trip_id == trip_id).delete()
        db.query(TripExpenseModel).filter(TripExpenseModel.trip_id == trip_id).delete()
        db.query(TripModel).filter(TripModel.id == trip_id, TripModel.user_id == user.id).delete()
        db.commit()
        log_event(f"Deleted trip {trip_id} via WebSocket")
        return {"status": "success", "message": "Trip deleted successfully"}

    elif reqname == "trips:get_itinerary":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        itinerary = db.query(ItineraryModel).filter(ItineraryModel.trip_id.in_(candidates)).first()
        if not itinerary:
            raise_if_trip_failed(trip_id, user.id)
            return None
        days = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itinerary.id).order_by(ItineraryDayModel.day_number).all()
        day_list = []
        acts_by_day = activities_by_day(db, [d.id for d in days])
        for d in days:
            acts = acts_by_day.get(d.id, [])
            day_list.append({
                "id": d.id,
                "dayNumber": d.day_number,
                "date": d.date,
                "title": d.title,
                "summary": d.summary,
                "theme": getattr(d, "theme", None),
                "activities": [
                    {
                        "id": a.id,
                        "timeSlot": a.time_slot,
                        "title": getattr(a, "title", getattr(a, "name", "")),
                        "name": getattr(a, "title", getattr(a, "name", "")),
                        "description": a.description,
                        "locationName": a.location_name,
                        "latitude": a.latitude,
                        "longitude": a.longitude,
                        "estimatedCostInr": getattr(a, "estimated_cost_inr", getattr(a, "estimated_cost", 0)),
                        "estimatedCost": getattr(a, "estimated_cost_inr", getattr(a, "estimated_cost", 0)),
                        "activityType": a.activity_type,
                        "bookingRequired": getattr(a, "booking_required", False),
                        "isConfirmed": getattr(a, "is_confirmed", False),
                        "isDone": bool(getattr(a, "is_done", False)),
                        "placeId": getattr(a, "place_id", None),
                        "verifyStatus": getattr(a, "verify_status", None),
                        "hoursStatus": getattr(a, "hours_status", None)
                    }
                    for a in acts
                ]
            })
        return {
            "id": itinerary.id,
            "tripId": itinerary.trip_id,
            "status": itinerary.status,
            "version": itinerary.version,
            "days": day_list
        }

    elif reqname == "trips:get_stays":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        stays = db.query(TripStayModel).filter(TripStayModel.trip_id.in_(candidates)).order_by(TripStayModel.created_at.desc()).all()
        return [
            {
                "id": s.id,
                "tripId": s.trip_id,
                "activityId": s.activity_id,
                "hotelName": s.hotel_name,
                "locationName": s.location_name,
                "checkInDate": s.check_in_date,
                "checkOutDate": s.check_out_date,
                "nights": s.nights,
                "pricePerNight": s.price_per_night,
                "totalPrice": s.total_price,
                "status": s.status,
                "confirmationCode": s.confirmation_code,
                "createdAt": s.created_at,
                "updatedAt": s.updated_at,
                "name": s.hotel_name,
                "address": s.location_name,
                "checkIn": s.check_in_date,
                "checkOut": s.check_out_date,
                "cost": s.total_price
            }
            for s in stays
        ]

    elif reqname == "trips:add_stay":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        resolved_trip = db.query(TripModel).filter(TripModel.id.in_(candidates)).first()
        target_trip_id = resolved_trip.id if resolved_trip else trip_id

        hotel_name = data.get("hotelName") or data.get("name") or "Hotel Stay"
        location_name = data.get("locationName") or data.get("address") or "City Center"
        check_in_date = data.get("checkInDate") or data.get("checkIn") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        check_out_date = data.get("checkOutDate") or data.get("checkOut") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        total_price = int(data.get("totalPrice") or data.get("cost") or 0)
        nights = int(data.get("nights") or 1)
        price_per_night = int(data.get("pricePerNight") or (total_price // max(nights, 1)))

        stay = TripStayModel(
            id=f"stay-{uuid.uuid4().hex[:8]}",
            trip_id=target_trip_id,
            hotel_name=hotel_name,
            location_name=location_name,
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            nights=nights,
            price_per_night=price_per_night,
            total_price=total_price,
            status=data.get("status", "SELECTED"),
            confirmation_code=data.get("confirmationCode"),
            created_at=datetime.now(timezone.utc).isoformat(),
            updated_at=datetime.now(timezone.utc).isoformat()
        )
        db.add(stay)
        db.commit()
        return {
            "id": stay.id,
            "tripId": stay.trip_id,
            "hotelName": stay.hotel_name,
            "locationName": stay.location_name,
            "checkInDate": stay.check_in_date,
            "checkOutDate": stay.check_out_date,
            "nights": stay.nights,
            "pricePerNight": stay.price_per_night,
            "totalPrice": stay.total_price,
            "status": stay.status,
            "name": stay.hotel_name,
            "address": stay.location_name,
            "checkIn": stay.check_in_date,
            "checkOut": stay.check_out_date,
            "cost": stay.total_price
        }

    elif reqname == "trips:get_transports":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        transports = db.query(TripTransportModel).filter(TripTransportModel.trip_id.in_(candidates)).order_by(TripTransportModel.created_at.desc()).all()
        return [
            {
                "id": t.id,
                "tripId": t.trip_id,
                "activityId": t.activity_id,
                "transportType": t.transport_type,
                "providerName": t.provider_name,
                "pickupLocation": t.pickup_location,
                "dropoffLocation": t.dropoff_location,
                "pickupTime": t.pickup_time,
                "estimatedFare": t.estimated_fare,
                "status": t.status,
                "bookingReference": t.booking_reference,
                "createdAt": t.created_at,
                "updatedAt": t.updated_at,
                "mode": t.transport_type,
                "details": f"{t.pickup_location} to {t.dropoff_location}",
                "departureTime": t.pickup_time,
                "cost": t.estimated_fare
            }
            for t in transports
        ]

    elif reqname == "trips:add_transport":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        resolved_trip = db.query(TripModel).filter(TripModel.id.in_(candidates)).first()
        target_trip_id = resolved_trip.id if resolved_trip else trip_id

        transport = TripTransportModel(
            id=f"trans-{uuid.uuid4().hex[:8]}",
            trip_id=target_trip_id,
            transport_type=data.get("transportType") or data.get("mode") or "CAB",
            provider_name=data.get("providerName") or "VoyageAI Ride",
            pickup_location=data.get("pickupLocation") or data.get("details") or "Pickup Point",
            dropoff_location=data.get("dropoffLocation") or "Destination Point",
            pickup_time=data.get("pickupTime") or data.get("departureTime") or datetime.now(timezone.utc).strftime("%H:%M"),
            estimated_fare=int(data.get("estimatedFare") or data.get("cost") or 0),
            status=data.get("status", "SELECTED"),
            booking_reference=data.get("bookingReference"),
            created_at=datetime.now(timezone.utc).isoformat(),
            updated_at=datetime.now(timezone.utc).isoformat()
        )
        db.add(transport)
        db.commit()
        return {
            "id": transport.id,
            "tripId": transport.trip_id,
            "transportType": transport.transport_type,
            "providerName": transport.provider_name,
            "pickupLocation": transport.pickup_location,
            "dropoffLocation": transport.dropoff_location,
            "pickupTime": transport.pickup_time,
            "estimatedFare": transport.estimated_fare,
            "status": transport.status,
            "mode": transport.transport_type,
            "details": f"{transport.pickup_location} to {transport.dropoff_location}",
            "departureTime": transport.pickup_time,
            "cost": transport.estimated_fare
        }

    elif reqname == "trips:get_expenses":
        trip_id = (data.get("trip_id") or "").strip()
        candidates = [trip_id, f"trip_{trip_id}", trip_id.replace("trip_", "")]
        expenses = db.query(TripExpenseModel).filter(TripExpenseModel.trip_id.in_(candidates)).order_by(TripExpenseModel.created_at.desc()).all()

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
                "createdAt": e.created_at,
                "description": e.title,
                "date": e.created_at
            }
            for e in expenses
        ]

    elif reqname == "trips:add_expense":
        import trip_actions
        return trip_actions.add_expense(
            db, user.id, data["trip_id"],
            title=data.get("title") or data.get("description"),
            amount=data.get("amount"),
            category=data.get("category"),
            paid_by=data.get("paidBy") or data.get("paid_by"),
            is_split=bool(data.get("isSplit") or False),
            created_at=data.get("createdAt") or data.get("date"),
        )

    elif reqname == "trips:weather_replan":
        trip_id = data.get("trip_id") or data.get("tripId")
        if not trip_id:
            raise ValueError("trip_id is required for weather_replan")
        return weather_replan_service(db, trip_id)

    elif reqname == "trips:optimize_day":
        trip_id = data.get("trip_id") or data.get("tripId")
        day_id = data.get("day_id") or data.get("dayId")
        goal = data.get("goal", "MINIMIZE_TRAVEL_TIME")
        if not trip_id or not day_id:
            raise ValueError("trip_id and day_id are required for optimize_day")
        return optimize_day_flow_service(db, trip_id, day_id, goal)

    elif reqname.startswith("trips:budget_rebalance_"):
        # Budget AI: preview -> apply (one transaction) -> undo. The engine is budget_rebalance.py; voice uses it too.
        import trip_actions
        trip_id = data.get("trip_id") or data.get("tripId")
        if reqname == "trips:budget_rebalance_propose":
            return trip_actions.budget_rebalance_propose(db, user.id, trip_id, data.get("amount"))
        if reqname == "trips:budget_rebalance_apply":
            return trip_actions.budget_rebalance_apply(
                db, user.id, trip_id, data.get("proposal_id") or data.get("proposalId"),
                data.get("change_ids") or data.get("changeIds"), data.get("amount"))
        if reqname == "trips:budget_rebalance_undo":
            return trip_actions.budget_rebalance_undo(db, user.id, trip_id, data.get("undo_id") or data.get("undoId"))
        if reqname == "trips:budget_rebalance_status":
            return trip_actions.budget_rebalance_status(db, user.id, trip_id)
        raise ValueError(f"Unknown action: {reqname}")

    elif reqname == "trips:refine":
        trip_id = data.get("trip_id") or data.get("tripId")
        actions = data.get("actions", [])
        if not trip_id:
            raise ValueError("trip_id is required for refine")
        return execute_refinement_actions_service(db, trip_id, actions)

    elif reqname == "trips:regenerate_itinerary":
        import trip_actions
        return trip_actions.regenerate_itinerary(db, user.id, data["trip_id"])

    elif reqname == "trips:set_activity_done":
        import trip_actions
        return trip_actions.set_activity_done(
            db, user.id, data["trip_id"], data.get("activity_id") or data.get("activityId"), bool(data.get("done", True)))

    elif reqname == "trips:set_budget":
        import trip_actions
        return trip_actions.set_trip_budget(db, user.id, data["trip_id"], data.get("amount"))

    elif reqname == "trips:swap_activity":
        import trip_actions
        return trip_actions.swap_activity(
            db, user.id, data["trip_id"], data.get("activity_id") or data.get("activityId"), data.get("replacement") or {})

    elif reqname.startswith("booking:"):
        # Booking stage 2: the screen's steps. Same state as voice (Redis only, keyed by the session user + trip).
        import booking_flow
        from redis_client import redis_conn as booking_redis
        trip = find_owned_trip(db, data["trip_id"], user.id)   # already owner-checked above (WS_TRIP_ACTIONS)
        return booking_flow.screen_action(booking_redis, db, user.id, trip, reqname, data)

    elif reqname == "places:save":
        # Voice step 5: the Undo of "unsave" (and a WS path for saving). Keyed by the session user only.
        import trip_actions
        place_id = str(data.get("place_id") or "").strip()[:300]
        title = str(data.get("title") or "").strip()[:200]
        if not place_id or not title:
            raise ValueError("place_id and title are required")
        fields = {k: data.get(k) for k in ("category", "rating", "location_name", "distance_text",
                                           "duration_text", "cost_text", "description")}
        return trip_actions.save_place(db, user.id, place_id=place_id, title=title, **fields)

    elif reqname == "places:unsave":
        import trip_actions
        place_id = str(data.get("place_id") or "").strip()[:300]
        if not place_id:
            raise ValueError("place_id is required")
        res = trip_actions.unsave_place(db, user.id, place_id)
        return {"status": res["status"], "place_id": res["place_id"]}

    else:
        raise ValueError(f"Unknown WebSocket request action: [{reqname}]")


class ConnectionRegistry:
    """Open /ws/app sockets, and which logged-in user (if any) each one belongs to."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_users: Dict[str, str] = {}

    async def connect(self, connection_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[connection_id] = websocket

    def set_user(self, connection_id: str, user_id: Optional[str]):
        if user_id:
            self.connection_users[connection_id] = user_id
        else:
            self.connection_users.pop(connection_id, None)

    def disconnect(self, connection_id: str):
        self.active_connections.pop(connection_id, None)
        self.connection_users.pop(connection_id, None)

    async def push_to_user(self, user_id: str, action: str, data: dict):
        """Sends a server event only to the sockets of one user."""
        frame = {"id": None, "action": action, "data": data}
        targets = [cid for cid, uid in self.connection_users.items() if uid == user_id]
        for cid in targets:
            ws = self.active_connections.get(cid)
            if not ws:
                continue
            try:
                await ws.send_json(frame)
            except Exception:
                self.disconnect(cid)


connection_registry = ConnectionRegistry()


def _ws_error_status(err: Exception) -> int:
    if isinstance(err, HTTPException):
        return err.status_code
    if isinstance(err, PermissionError):
        return 401
    if isinstance(err, LookupError):
        return 404
    if isinstance(err, PlaceOutsideTripArea):
        return 422
    if isinstance(err, limits.PlanLimitError):
        return 402
    if isinstance(err, open_places.PlaceClosed):
        return 409
    if isinstance(err, open_places.PlacesUnavailable):
        return 503
    import budget_rebalance
    if isinstance(err, budget_rebalance.StaleProposal):
        return 409
    if isinstance(err, budget_rebalance.ProposalExpired):
        return 410
    return 400


def _ws_error_message(err: Exception) -> str:
    if isinstance(err, HTTPException):
        return str(err.detail)
    if isinstance(err, open_places.PlaceClosed):
        return err.message
    if isinstance(err, open_places.PlacesUnavailable):
        return SWAP_HOURS_DOWN
    if isinstance(err, (PermissionError, LookupError, ValueError, limits.PlanLimitError)):
        return str(err)
    return "Request failed"


def build_ws_app_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.websocket("/ws/location")
    async def websocket_location_endpoint(
        websocket: WebSocket,
        token: Optional[str] = Query(None),
        trip_id: Optional[str] = Query(None)
    ):
        """
        Real-time WebSocket endpoint for continuous GPS streaming & subscriber broadcast.
        Validates user authentication and trip ownership.
        """
        import math
        from datetime import datetime, timezone

        user_id = f"guest_{uuid.uuid4().hex[:10]}"
        is_authenticated = False
        if token:
            db = SessionLocal()
            try:
                session = await run_in_threadpool(resolve_ws_session, db, token)
                if session:
                    user_id = session[0].id
                    is_authenticated = True
                # Only the trip owner may join a trip's live-location room.
                if trip_id:
                    owned = is_authenticated and await run_in_threadpool(find_owned_trip, db, trip_id, user_id)
                    if not owned:
                        await websocket.accept()
                        await websocket.close(code=4003)
                        return
            finally:
                db.close()
        elif trip_id:
            await websocket.accept()
            await websocket.close(code=4003)
            return

        await location_manager.connect(websocket, user_id, trip_id)
        log_event(f"🔌 [WS LOCATION CONNECTED] User: {user_id} | Trip: {trip_id or 'Global'}")

        try:
            while True:
                data = await websocket.receive_json()
                lat = data.get("lat") if data.get("lat") is not None else data.get("latitude")
                lng = data.get("lng") if data.get("lng") is not None else data.get("longitude")
                acc = data.get("accuracy") if data.get("accuracy") is not None else data.get("accuracy_meters")
                source = data.get("source", "gps")
                address_name = data.get("address_name") or "Live Position"
                req_trip_id = trip_id  # only the room joined (and ownership-checked) at connect time

                if lat is not None and lng is not None:
                    uid_key = user_id
                    distance_delta_m = None
                    if uid_key in _user_location_history and len(_user_location_history[uid_key]) > 0:
                        last = _user_location_history[uid_key][-1]
                        lat1, lon1 = math.radians(last["latitude"]), math.radians(last["longitude"])
                        lat2, lon2 = math.radians(lat), math.radians(lng)
                        dlat = lat2 - lat1
                        dlon = lon2 - lon1
                        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
                        distance_delta_m = round(6371000 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

                    is_accurate = True if (source != "gps" or acc is None or acc <= 1000) else False

                    entry = {
                        "latitude": lat,
                        "longitude": lng,
                        "accuracy_meters": acc,
                        "heading": data.get("heading"),
                        "speed": data.get("speed"),
                        "address_name": address_name,
                        "source": source,
                        "is_accurate": is_accurate,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "distance_delta_m": distance_delta_m,
                        "trip_id": req_trip_id
                    }

                    if uid_key not in _user_location_history:
                        _user_location_history[uid_key] = []
                    _user_location_history[uid_key].append(entry)
                    if len(_user_location_history[uid_key]) > 100:
                        _user_location_history[uid_key] = _user_location_history[uid_key][-100:]

                    # Send ACK back to client
                    await websocket.send_json({
                        "type": "location_ack",
                        "status": "success",
                        "timestamp": entry["timestamp"],
                        "distance_delta_m": distance_delta_m
                    })

                    # Broadcast to trip subscribers if active
                    if req_trip_id:
                        await location_manager.broadcast_to_trip(
                            req_trip_id,
                            {
                                "type": "location_broadcast",
                                "user_id": user_id,
                                "trip_id": req_trip_id,
                                "location": entry
                            },
                            websocket
                        )

        except WebSocketDisconnect:
            location_manager.disconnect(websocket, user_id, trip_id)
            log_event(f"🔌 [WS LOCATION DISCONNECTED] User: {user_id} | Trip: {trip_id or 'Global'}")
        except Exception as e:
            location_manager.disconnect(websocket, user_id, trip_id)
            log_event(f"⚠️ [WS LOCATION ERROR] User: {user_id} | Error: {e}")
        finally:
            if not is_authenticated:
                _user_location_history.pop(user_id, None)

    @router.websocket("/ws")
    @router.websocket("/ws/app")
    @router.websocket("/ws/tour-app")
    async def websocket_tour_app_endpoint(websocket: WebSocket):
        """
        Central WebSocket endpoint for the app.
        Frames: { id, action, payload } (or legacy { requestId, reqname, data }).
        Every frame carries its own login token; the user is checked per frame.
        """
        conn_id = f"conn_{uuid.uuid4().hex[:10]}"
        guest_key = f"guest_{conn_id}"
        client_ip = normalize_ip(client_ip_from(websocket.headers, websocket.client.host if websocket.client else None))
        await connection_registry.connect(conn_id, websocket)

        try:
            while True:
                frame = await websocket.receive_json()

                req_id = frame.get("id") or frame.get("requestId")
                action = frame.get("action") or frame.get("reqname")
                payload = frame.get("payload") if "payload" in frame else (frame.get("data") or {})
                if not action:
                    continue
                if not isinstance(payload, dict):
                    payload = {}

                db = SessionLocal()
                try:
                    token = extract_ws_token(websocket, payload)
                    session = await run_in_threadpool(resolve_ws_session, db, token)
                    user_id = session[0].id if session else None
                    connection_registry.set_user(conn_id, user_id)

                    bucket, limit = WS_RATE_LIMITS.get(action, WS_GENERAL_LIMIT)
                    # Login is limited per network so it can't be used to guess passwords.
                    subject = client_ip if bucket == "login" or not user_id else user_id
                    await check_ws_rate_limit(bucket, subject, limit)

                    result = await process_ws_action(action, payload, db, websocket, session=session, guest_key=guest_key)
                    response_frame = {
                        "id": req_id,
                        "action": f"{action}:reply",
                        "status": 200,
                        "data": jsonable_encoder(result),
                        "error": None,
                        "type": "response",
                        "reqname": f"{action}:response",
                        "requestId": req_id
                    }
                except Exception as err:
                    status_code = _ws_error_status(err)
                    if status_code >= 500 or status_code == 400 and not isinstance(err, (ValueError, HTTPException)):
                        import traceback
                        traceback.print_exc()
                    log_event(f"[WS ACTION ERROR] {action}: {err}")
                    response_frame = {
                        "id": req_id,
                        "action": f"{action}:reply",
                        "status": status_code,
                        "data": err.payload() if isinstance(err, limits.PlanLimitError) else None,
                        "error": _ws_error_message(err),
                        "error_code": (err.code if isinstance(err, (PlaceOutsideTripArea, open_places.PlaceClosed))
                                       else "PLAN_LIMIT" if isinstance(err, limits.PlanLimitError)
                                       else "HOURS_UNAVAILABLE" if isinstance(err, open_places.PlacesUnavailable) else None),
                        "type": "response",
                        "reqname": f"{action}:response",
                        "requestId": req_id
                    }
                finally:
                    db.close()

                await websocket.send_json(response_frame)

        except WebSocketDisconnect:
            pass
        except Exception as e:
            log_event(f"[WS ERROR] {e}")
        finally:
            connection_registry.disconnect(conn_id)
            _user_location_history.pop(guest_key, None)

    return router
