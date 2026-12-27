"""Trips: list, create, read, update, delete, and a trip's stays, transports and booking.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Header, Depends, Request, status
from typing import Callable, Optional, Any
from sqlalchemy.orm import Session
import uuid
from datetime import datetime, timezone
from pydantic import BaseModel

from database import get_db
from models import AuthUser
from models_trip import TripModel
from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
from models_package import TripStayModel, TripTransportModel, TripExpenseModel
import auth
from trip_lifecycle import (
    create_trip_for_user,
    serialize_trip,
    close_finished_trips,
    activities_by_day,
    TripValidationError,
)
from ownership import require_owned_trip
from billing import limits
from deps import (
    ai_limiter,
    extract_token,
    general_limiter,
    get_user_or_guest,
    log_event,
    raise_if_trip_failed,
    TRIPS_CREATED_TOTAL,
    verify_trip_ownership,
)


class TripUpdateSchema(BaseModel):
    status: Optional[str] = None
    title: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    destination: Optional[Any] = None
    budget: Optional[Any] = None
    travelers: Optional[Any] = None
    itineraryStatus: Optional[str] = None
    itinerary_status: Optional[str] = None

    class Config:
        extra = "allow"


def _trip_days(start, end) -> Optional[int]:
    try:
        first, last = (datetime.strptime(str(v)[:10], "%Y-%m-%d").date() for v in (start, end))
    except ValueError:
        return None
    return (last - first).days + 1


def _check_new_length(db: Session, user_id: str, trip, start: Optional[str], end: Optional[str]) -> None:
    """A date edit may not make a trip longer than the plan allows. A trip already longer can still be moved."""
    if not (start or end) or not limits.limits_enabled():
        return
    new_days = _trip_days(start or trip.start_date, end or trip.end_date)
    if new_days is None:
        raise HTTPException(status_code=400, detail="Dates must be in YYYY-MM-DD format.")
    if new_days > (_trip_days(trip.start_date, trip.end_date) or 0):
        limits.check_cap(db, user_id, "trip_max_days", new_days)


def _booking_rest(trip_id: str, action: str, payload: Optional[dict], current_user: AuthUser, db: Session):
    """REST fallback of WS booking:* (booking stage 2: questions only; nothing is saved to the DB or sent)."""
    import booking_flow
    from redis_client import redis_conn as booking_redis
    trip = verify_trip_ownership(trip_id, current_user.id, db)
    try:
        return booking_flow.screen_action(booking_redis, db, current_user.id, trip, action, payload or {})
    except booking_flow.BookingError as err:
        raise HTTPException(status_code=400, detail={"code": err.code, "message": str(err)})


def build_trips_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    # ── TRIP DOMAIN ENDPOINTS ──

    @router.get("/api/trips", dependencies=[Depends(general_limiter)])
    def get_trips(current_user: AuthUser = Depends(get_user_or_guest), db: Session = Depends(get_db)):
        if not current_user or current_user.id.startswith("guest_"):
            return []
        db_trips = db.query(TripModel).filter(TripModel.user_id == current_user.id).order_by(TripModel.created_at.desc()).all()
        close_finished_trips(db, db_trips)
        result = []
        for t in db_trips:
            result.append({
                "id": t.id,
                "userId": t.user_id,
                "title": t.title,
                "status": t.status,
                "itineraryStatus": t.itinerary_status,
                "startDate": t.start_date,
                "endDate": t.end_date,
                "totalDays": t.total_days,
                "destination": t.destination,
                "coverMedia": t.cover_media,
                "travelers": t.travelers,
                "preferencesSnapshot": t.preferences_snapshot,
                "budget": t.budget,
                "progress": t.progress,
                "createdAt": t.created_at,
                "updatedAt": t.updated_at
            })
        return result

    @router.post("/trips", status_code=status.HTTP_201_CREATED, dependencies=[Depends(ai_limiter)])
    @router.post("/api/trips", status_code=status.HTTP_201_CREATED, dependencies=[Depends(ai_limiter)])
    def create_trip(
        trip_data: dict,
        request: Request,
        authorization: Optional[str] = Header(None),
        db: Session = Depends(get_db)
    ):
        token = extract_token(request, authorization)
        try:
            auth_user, user_profile, user_prefs = auth.get_session_user(db, token)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired session")
        try:
            result = create_trip_for_user(db, auth_user, user_profile, user_prefs, trip_data)
            try:
                TRIPS_CREATED_TOTAL.inc()
            except Exception:
                pass
            return result
        except TripValidationError as err:
            raise HTTPException(status_code=400, detail=str(err))

    @router.patch("/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    @router.patch("/api/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    @router.put("/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    @router.put("/api/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    def update_trip_endpoint(
        trip_id: str,
        payload: TripUpdateSchema,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip = require_owned_trip(db, trip_id, current_user.id)
        _check_new_length(db, current_user.id, trip,
                          payload.start_date or payload.startDate, payload.end_date or payload.endDate)

        if payload.status:
            trip.status = payload.status.upper()
        if payload.title:
            trip.title = payload.title
        if payload.start_date or payload.startDate:
            trip.start_date = payload.start_date or payload.startDate
        if payload.end_date or payload.endDate:
            trip.end_date = payload.end_date or payload.endDate
        if payload.itinerary_status or payload.itineraryStatus:
            trip.itinerary_status = payload.itinerary_status or payload.itineraryStatus
        if payload.destination:
            trip.destination = payload.destination if isinstance(payload.destination, dict) else {"name": str(payload.destination)}
        if payload.budget:
            trip.budget = payload.budget if isinstance(payload.budget, dict) else {"total": payload.budget}
        if payload.travelers:
            trip.travelers = payload.travelers if isinstance(payload.travelers, list) else [payload.travelers]

        now_iso = datetime.now(timezone.utc).isoformat()
        trip.updated_at = now_iso

        db.commit()
        db.refresh(trip)

        return {
            "status": "success",
            "trip_id": trip.id,
            "tripId": trip.id,
            "new_status": trip.status,
            "title": trip.title,
            "message": f"Trip updated to {trip.status}",
            "updatedAt": trip.updated_at
        }

    @router.get("/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    @router.get("/api/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    def get_trip_by_id(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        if not db.query(TripModel.id).filter(TripModel.id == trip_id).first():
            raise_if_trip_failed(trip_id, current_user.id)
        trip = require_owned_trip(db, trip_id, current_user.id)
        close_finished_trips(db, [trip])

        # Aggregate linked resources
        stays = db.query(TripStayModel).filter(TripStayModel.trip_id == trip.id).order_by(TripStayModel.created_at.desc()).all()
        transports = db.query(TripTransportModel).filter(TripTransportModel.trip_id == trip.id).order_by(TripTransportModel.created_at.desc()).all()
        expenses = db.query(TripExpenseModel).filter(TripExpenseModel.trip_id == trip.id).order_by(TripExpenseModel.created_at.desc()).all()

        itinerary_data = None
        itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip.id).first()
        if itin:
            days = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).order_by(ItineraryDayModel.day_number.asc()).all()
            acts_by_day = activities_by_day(db, [d.id for d in days])
            itinerary_data = {
                "id": itin.id,
                "tripId": itin.trip_id,
                "status": itin.status,
                "version": itin.version,
                "days": [
                    {
                        "id": d.id,
                        "dayNumber": d.day_number,
                        "date": d.date,
                        "title": d.title,
                        "summary": d.summary,
                        "activities": [
                            {
                                "id": a.id,
                                "timeSlot": a.time_slot,
                                "title": a.title,
                                "description": a.description,
                                "activityType": a.activity_type,
                                "locationName": a.location_name,
                                "latitude": a.latitude,
                                "longitude": a.longitude,
                                "estimatedCostInr": a.estimated_cost_inr,
                                "isConfirmed": a.is_confirmed,
                                "isDone": bool(a.is_done),
                                "placeId": getattr(a, "place_id", None),
                                "verifyStatus": getattr(a, "verify_status", None),
                                "hoursStatus": getattr(a, "hours_status", None)
                            }
                            for a in acts_by_day.get(d.id, [])
                        ]
                    }
                    for d in days
                ]
            }

        return {
            "id": trip.id,
            "tripId": trip.id,
            "userId": trip.user_id,
            "title": trip.title,
            "status": trip.status,
            "itinerary_status": trip.itinerary_status,
            "itineraryStatus": trip.itinerary_status,
            "startDate": trip.start_date,
            "endDate": trip.end_date,
            "totalDays": trip.total_days,
            "destination": trip.destination,
            "origin": serialize_trip(trip, db)["origin"],
            "travelers": trip.travelers,
            "adultsCount": sum(1 for t in (trip.travelers or []) if t.get("type") != "CHILD"),
            "childrenCount": sum(1 for t in (trip.travelers or []) if t.get("type") == "CHILD"),
            "coverMedia": trip.cover_media,
            "preferencesSnapshot": trip.preferences_snapshot,
            "budget": trip.budget,
            "progress": trip.progress,
            "createdAt": trip.created_at,
            "updatedAt": trip.updated_at,
            "stays": [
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
                    "updatedAt": s.updated_at
                }
                for s in stays
            ],
            "transports": [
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
                    "updatedAt": t.updated_at
                }
                for t in transports
            ],
            "expenses": [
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
            ],
            "itinerary": itinerary_data
        }

    @router.delete("/api/trips/{trip_id}", dependencies=[Depends(general_limiter)])
    def delete_trip(trip_id: str, current_user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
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
        db.query(TripModel).filter(TripModel.id == trip_id, TripModel.user_id == current_user.id).delete()
        db.commit()
        log_event(f"🗑️ Deleted trip {trip_id} from PostgreSQL")
        return {"message": "Trip deleted successfully"}

    # ── PACKAGE DIMENSION ENDPOINTS (STAYS, TRANSPORTS, EXPENSES) ──


    @router.post("/api/trips/{trip_id}/stays", status_code=status.HTTP_201_CREATED, dependencies=[Depends(general_limiter)])
    def create_trip_stay(
        trip_id: str,
        stay_data: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        stay_id = f"stay_{uuid.uuid4().hex[:12]}"
        now = datetime.utcnow().isoformat() + "Z"

        status_val = stay_data.get("status", "SELECTED")
        if status_val not in ["RECOMMENDED", "SELECTED", "PENDING", "CONFIRMED", "CANCELLED"]:
            status_val = "SELECTED"

        new_stay = TripStayModel(
            id=stay_id,
            trip_id=trip_id,
            activity_id=stay_data.get("activityId"),
            hotel_name=stay_data.get("hotelName", "Hotel"),
            location_name=stay_data.get("locationName", "Central Location"),
            check_in_date=stay_data.get("checkInDate", "2026-10-15"),
            check_out_date=stay_data.get("checkOutDate", "2026-10-19"),
            nights=stay_data.get("nights", 4),
            price_per_night=stay_data.get("pricePerNight", 0),
            total_price=stay_data.get("totalPrice", 0),
            status=status_val,
            confirmation_code=stay_data.get("confirmationCode"),
            created_at=now,
            updated_at=now
        )
        db.add(new_stay)
        db.commit()
        log_event(f"🏨 Persisted stay for trip {trip_id}: {new_stay.hotel_name} (ID: {stay_id})")

        return {
            "id": new_stay.id,
            "tripId": new_stay.trip_id,
            "activityId": new_stay.activity_id,
            "hotelName": new_stay.hotel_name,
            "locationName": new_stay.location_name,
            "checkInDate": new_stay.check_in_date,
            "checkOutDate": new_stay.check_out_date,
            "nights": new_stay.nights,
            "pricePerNight": new_stay.price_per_night,
            "totalPrice": new_stay.total_price,
            "status": new_stay.status,
            "confirmationCode": new_stay.confirmation_code,
            "createdAt": new_stay.created_at,
            "updatedAt": new_stay.updated_at
        }

    @router.get("/api/trips/{trip_id}/stays", dependencies=[Depends(general_limiter)])
    def get_trip_stays(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        stays = db.query(TripStayModel).filter(TripStayModel.trip_id == trip_id).order_by(TripStayModel.created_at.desc()).all()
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
                "updatedAt": s.updated_at
            }
            for s in stays
        ]

    @router.post("/api/trips/{trip_id}/transports", status_code=status.HTTP_201_CREATED, dependencies=[Depends(general_limiter)])
    def create_trip_transport(
        trip_id: str,
        transport_data: dict,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        transport_id = f"trsp_{uuid.uuid4().hex[:12]}"
        now = datetime.utcnow().isoformat() + "Z"

        status_val = transport_data.get("status", "SELECTED")
        if status_val not in ["RECOMMENDED", "SELECTED", "PENDING", "CONFIRMED", "CANCELLED"]:
            status_val = "SELECTED"

        new_transport = TripTransportModel(
            id=transport_id,
            trip_id=trip_id,
            activity_id=transport_data.get("activityId"),
            transport_type=transport_data.get("transportType", "CAB"),
            provider_name=transport_data.get("providerName", "VoyageAI Ride"),
            pickup_location=transport_data.get("pickupLocation", "Current Location"),
            dropoff_location=transport_data.get("dropoffLocation", "Destination"),
            pickup_time=transport_data.get("pickupTime", "Immediate"),
            estimated_fare=transport_data.get("estimatedFare", 0),
            status=status_val,
            booking_reference=transport_data.get("bookingReference"),
            created_at=now,
            updated_at=now
        )
        db.add(new_transport)
        db.commit()
        log_event(f"🚗 Persisted transport for trip {trip_id}: {new_transport.provider_name} (ID: {transport_id})")

        return {
            "id": new_transport.id,
            "tripId": new_transport.trip_id,
            "activityId": new_transport.activity_id,
            "transportType": new_transport.transport_type,
            "providerName": new_transport.provider_name,
            "pickupLocation": new_transport.pickup_location,
            "dropoffLocation": new_transport.dropoff_location,
            "pickupTime": new_transport.pickup_time,
            "estimatedFare": new_transport.estimated_fare,
            "status": new_transport.status,
            "bookingReference": new_transport.booking_reference,
            "createdAt": new_transport.created_at,
            "updatedAt": new_transport.updated_at
        }

    @router.get("/api/trips/{trip_id}/transports", dependencies=[Depends(general_limiter)])
    def get_trip_transports(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        transports = db.query(TripTransportModel).filter(TripTransportModel.trip_id == trip_id).order_by(TripTransportModel.created_at.desc()).all()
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
                "updatedAt": t.updated_at
            }
            for t in transports
        ]

    @router.get("/api/trips/{trip_id}/booking", dependencies=[Depends(general_limiter)])
    def booking_get_endpoint(trip_id: str, current_user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)):
        return _booking_rest(trip_id, "booking:get", None, current_user, db)

    @router.get("/api/trips/{trip_id}/booking/request", dependencies=[Depends(general_limiter)])
    def booking_request_endpoint(trip_id: str, current_user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)):
        """Read-only: the owner's latest booking request for this trip (number + status), or null."""
        return _booking_rest(trip_id, "booking:request", None, current_user, db)

    @router.post("/api/trips/{trip_id}/booking/start", dependencies=[Depends(general_limiter)])
    def booking_start_endpoint(trip_id: str, payload: Optional[dict] = None, current_user: AuthUser = Depends(get_current_user),
                               db: Session = Depends(get_db)):
        return _booking_rest(trip_id, "booking:start", payload, current_user, db)

    @router.post("/api/trips/{trip_id}/booking/answer", dependencies=[Depends(general_limiter)])
    def booking_answer_endpoint(trip_id: str, payload: dict, current_user: AuthUser = Depends(get_current_user),
                                db: Session = Depends(get_db)):
        return _booking_rest(trip_id, "booking:answer", payload, current_user, db)

    @router.post("/api/trips/{trip_id}/booking/back", dependencies=[Depends(general_limiter)])
    def booking_back_endpoint(trip_id: str, current_user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)):
        return _booking_rest(trip_id, "booking:back", None, current_user, db)

    @router.delete("/api/trips/{trip_id}/booking", dependencies=[Depends(general_limiter)])
    def booking_cancel_endpoint(trip_id: str, current_user: AuthUser = Depends(get_current_user), db: Session = Depends(get_db)):
        return _booking_rest(trip_id, "booking:cancel", None, current_user, db)

    return router
