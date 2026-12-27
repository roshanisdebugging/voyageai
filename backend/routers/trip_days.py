"""A trip's itinerary: read, add, swap, edit, mark done, optimize, replan, refine, regenerate.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import Callable, Optional, List, Dict, Any, Union
from sqlalchemy.orm import Session
import json
import uuid
from datetime import datetime, timezone
from pydantic import BaseModel

from database import get_db
from models import AuthUser
from trip_lifecycle import activities_by_day
from ownership import trip_id_candidates, find_owned_trip, find_owned_activity, require_owned_activity
from task_queue import enqueue_itinerary_generation
from itinerary_service import optimize_day_flow_service, weather_replan_service, execute_refinement_actions_service
from trip_area import PlaceOutsideTripArea, require_place_in_trip_area, require_replacement_in_trip_area
import open_places
import demo as _demo
from deps import (
    ai_limiter,
    ai_trip_limiter,
    general_limiter,
    get_current_user_or_guest,
    get_user_or_guest,
    log_event,
    open_swap_options,
    raise_if_trip_failed,
    verify_trip_ownership,
)


class AddItineraryItemRequest(BaseModel):
    trip_id: Optional[str] = "active_trip"
    destination: Optional[str] = ""
    item_id: Optional[str] = None
    title: str
    location: Optional[str] = ""
    location_name: Optional[str] = None
    tag: Optional[str] = None
    price: Optional[Union[str, int, float]] = None
    estimated_cost_inr: Optional[int] = None
    day_id: Optional[str] = None
    day_number: Optional[int] = 1
    time_slot: Optional[str] = "Morning"
    scheduled_time: Optional[str] = None
    order_index: Optional[int] = 0
    activity_type: Optional[str] = None
    is_confirmed: Optional[bool] = True
    latitude: Optional[float] = None    # where the place is, for the trip-area check
    longitude: Optional[float] = None


# ── DEDICATED ACTIVITY SWAP ENGINE ENDPOINTS ──

class SwapRecommendationRequest(BaseModel):
    trip_id: Optional[str] = "active_trip"
    destination: str
    activity_title: str
    category: Optional[str] = "Sights"
    day_number: Optional[int] = 1
    activity_id: Optional[str] = None


class ExecuteSwapRequest(BaseModel):
    trip_id: Optional[str] = "active_trip"
    day_number: Optional[int] = 1
    old_activity_id: str
    new_activity: dict


class ActivityReplacementPayload(BaseModel):
    name: str
    description: Optional[str] = None
    timeSlot: Optional[str] = None
    locationName: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimatedCost: Optional[int] = 0
    activityType: Optional[str] = "SIGHTSEEING"


class ActivityPatchRequest(BaseModel):
    isConfirmed: Optional[bool] = None
    is_confirmed: Optional[bool] = None
    status: Optional[str] = None
    title: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    timeSlot: Optional[str] = None
    time_slot: Optional[str] = None
    startTime: Optional[str] = None
    locationName: Optional[str] = None
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimatedCost: Optional[int] = None
    estimatedCostInr: Optional[int] = None
    activityType: Optional[str] = None
    bookingRequired: Optional[bool] = None
    bookingReferenceId: Optional[str] = None
    booking_reference_id: Optional[str] = None
    itineraryId: Optional[str] = None
    dayId: Optional[str] = None
    replacement: Optional[Dict[str, Any]] = None
    new_activity: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class ActivitySwapRequest(BaseModel):
    itineraryId: Optional[str] = None
    dayId: Optional[str] = None
    replacement: Optional[ActivityReplacementPayload] = None


class UniversalSwapRequest(BaseModel):
    trip_id: Optional[str] = None
    tripId: Optional[str] = None
    activity_id: Optional[str] = None
    activityId: Optional[str] = None
    old_activity_id: Optional[str] = None
    day_id: Optional[str] = None
    dayId: Optional[str] = None
    day_number: Optional[int] = None
    itinerary_id: Optional[str] = None
    itineraryId: Optional[str] = None
    new_activity: Optional[Dict[str, Any]] = None
    replacement: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class DayOptimizationRequest(BaseModel):
    goal: Optional[str] = "MINIMIZE_TRAVEL_TIME"


class RefinementExecutionRequest(BaseModel):
    actions: List[Dict[str, Any]]


def process_activity_swap_mutation(
    trip_id: Optional[str],
    activity_id: Optional[str],
    rep_data: Dict[str, Any],
    db: Session,
    current_user: Optional[AuthUser] = None
) -> Dict[str, Any]:
    from redis_client import redis_conn
    from models_trip import TripModel
    from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
    from models_package import TripExpenseModel

    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")

    # 1. Resolve the activity, only within the user's own trips
    owned = find_owned_activity(db, activity_id, current_user.id)
    if not owned:
        raise HTTPException(status_code=404, detail="Activity not found to swap")
    activity, target_trip = owned
    if trip_id and trip_id != "active_trip" and target_trip.id not in trip_id_candidates(trip_id):
        raise HTTPException(status_code=404, detail="Activity not found to swap")

    day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == activity.day_id).first()
    # Opening hours (PLAN.md T4): a new place must be open at the activity's date and slot (its own unless one is sent).
    place_changed = open_places.swap_changes_place(activity, rep_data)
    checked_place = open_places.guard_swap(target_trip, activity, day.date if day else None, rep_data)
    if checked_place is not None:
        rep_data = {**rep_data, "latitude": checked_place.lat, "longitude": checked_place.lng}
    require_replacement_in_trip_area(target_trip, activity, rep_data.get("latitude"), rep_data.get("longitude"))

    # 3. Apply Fields from replacement payload
    new_title = rep_data.get("name") or rep_data.get("title") or activity.title
    new_desc = rep_data.get("description") or activity.description
    new_time = rep_data.get("timeSlot") or rep_data.get("time_slot") or rep_data.get("startTime") or activity.time_slot
    new_loc = rep_data.get("locationName") or rep_data.get("location") or activity.location_name
    new_lat = rep_data.get("latitude") if rep_data.get("latitude") is not None else activity.latitude
    new_lng = rep_data.get("longitude") if rep_data.get("longitude") is not None else activity.longitude
    raw_cost = rep_data.get("estimatedCost") or rep_data.get("estimatedCostInr") or rep_data.get("cost")
    new_cost = int(raw_cost) if raw_cost is not None else activity.estimated_cost_inr
    new_type = rep_data.get("activityType") or rep_data.get("category") or rep_data.get("tag") or activity.activity_type

    activity.title = new_title
    activity.description = new_desc
    activity.time_slot = new_time
    activity.location_name = new_loc
    if new_lat is not None:
        activity.latitude = float(new_lat)
    if new_lng is not None:
        activity.longitude = float(new_lng)
    activity.estimated_cost_inr = new_cost
    if new_type:
        activity.activity_type = new_type
    open_places.apply_place(activity, checked_place, place_changed)

    if "isConfirmed" in rep_data:
        activity.is_confirmed = bool(rep_data["isConfirmed"])
    elif "is_confirmed" in rep_data:
        activity.is_confirmed = bool(rep_data["is_confirmed"])
    elif "status" in rep_data and isinstance(rep_data["status"], str):
        activity.is_confirmed = rep_data["status"].upper() in ["COMPLETED", "CONFIRMED", "DONE", "TRUE"]

    # 4. Update linked expense
    if target_trip:
        linked_expense = db.query(TripExpenseModel).filter(
            TripExpenseModel.trip_id == target_trip.id,
            TripExpenseModel.activity_id == activity.id
        ).first()
        if linked_expense:
            linked_expense.title = f"Activity: {activity.title}"
            linked_expense.amount = float(activity.estimated_cost_inr)

    db.commit()
    db.refresh(activity)

    # 5. Flush Redis spotlight or trip cache if present
    if redis_conn and target_trip:
        try:
            day_num = day.day_number if day else 1
            day_key = f"trip:{target_trip.id}:day:{day_num}"
            redis_conn.delete(day_key)
            redis_conn.delete(f"trip:{target_trip.id}:summary")
        except Exception:
            pass

    log_event(f"🔄 Swapped activity {activity.id} -> New Title: '{activity.title}' (Cost: ₹{activity.estimated_cost_inr})")

    return {
        "status": "SUCCESS",
        "message": f"Activity swapped successfully with '{activity.title}'",
        "tripId": target_trip.id if target_trip else (trip_id or ""),
        "dayId": day.id if day else None,
        "updatedActivity": {
            "id": activity.id,
            "timeSlot": activity.time_slot,
            "title": activity.title,
            "description": activity.description,
            "activityType": activity.activity_type,
            "locationName": activity.location_name,
            "latitude": activity.latitude,
            "longitude": activity.longitude,
            "estimatedCostInr": activity.estimated_cost_inr,
            "isConfirmed": activity.is_confirmed,
            "placeId": activity.place_id,
            "verifyStatus": activity.verify_status,
            "hoursStatus": activity.hours_status
        }
    }


def build_trip_days_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/trips/itinerary/add")
    def add_to_itinerary(
        req: AddItineraryItemRequest,
        user_data = Depends(get_current_user_or_guest),
        db: Session = Depends(get_db)
    ):
        from redis_client import redis_conn
        from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel

        current_user, user_profile, user_prefs, is_authenticated = user_data
        if not is_authenticated or not current_user or current_user.id.startswith("guest_"):
            raise HTTPException(status_code=401, detail="Please log in to add places to a trip.")

        # The trip must be named explicitly. A missing ID or the old "active_trip" placeholder (a stale button with no
        # trip open) is refused, and there is no fallback to "the latest trip": that wrote to the wrong trip.
        req_trip_id = (req.trip_id or "").strip()
        if not req_trip_id or req_trip_id == "active_trip":
            raise HTTPException(status_code=404, detail="No trip is open. Open a trip first, then add places to it.")
        target_trip = find_owned_trip(db, req_trip_id, current_user.id)
        if not target_trip:
            raise HTTPException(status_code=404, detail="Trip not found.")

        # A place far from the trip's destination is refused (the app hides the Add button with the same rule).
        require_place_in_trip_area(target_trip, req.latitude, req.longitude)

        target_trip_id = target_trip.id
        day_num = req.day_number or 1

        cost_val = 0
        if req.estimated_cost_inr is not None:
            cost_val = int(req.estimated_cost_inr)
        elif req.price:
            import re
            digits = re.findall(r'\d+', str(req.price))
            if digits:
                cost_val = int("".join(digits))

        loc_name = req.location_name or req.location or req.destination or "Local Spot"
        act_type = req.activity_type or req.tag or "SIGHTSEEING"

        new_activity_payload = {
            "id": req.item_id or f"act_{uuid.uuid4().hex[:12]}",
            "title": req.title,
            "location": loc_name,
            "location_name": loc_name,
            "tag": act_type,
            "activity_type": act_type,
            "price": f"₹{cost_val}" if cost_val > 0 else (str(req.price) if req.price else "Free Entry"),
            "estimated_cost_inr": cost_val,
            "time_slot": req.time_slot or req.scheduled_time or "Morning",
            "scheduled_time": req.scheduled_time or "10:00 AM",
            "is_confirmed": True
        }

        # 1. Commit to PostgreSQL Database
        try:
            now_iso = datetime.now(timezone.utc).isoformat()
            itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == target_trip.id).first()
            if not itin:
                itin = ItineraryModel(
                    id=f"itin_{uuid.uuid4().hex[:12]}",
                    trip_id=target_trip.id,
                    status="READY",
                    created_at=now_iso,
                    updated_at=now_iso
                )
                db.add(itin)
                db.flush()

            day_record = None
            if req.day_id:
                day_record = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == req.day_id).first()

            if not day_record:
                day_record = db.query(ItineraryDayModel).filter(
                    ItineraryDayModel.itinerary_id == itin.id,
                    ItineraryDayModel.day_number == day_num
                ).first()

            if not day_record:
                day_record = ItineraryDayModel(
                    id=req.day_id or f"day_{uuid.uuid4().hex[:12]}",
                    itinerary_id=itin.id,
                    day_number=day_num,
                    date=f"Day {day_num}",
                    title=f"Day {day_num} Highlights",
                    summary=f"Curated schedule for Day {day_num}"
                )
                db.add(day_record)
                db.flush()

            day_num = day_record.day_number

            act_id = new_activity_payload["id"]
            existing_act = db.query(ItineraryActivityModel).filter(
                ItineraryActivityModel.day_id == day_record.id,
                ItineraryActivityModel.title == req.title
            ).first()

            if not existing_act:
                new_act = ItineraryActivityModel(
                    id=act_id,
                    day_id=day_record.id,
                    time_slot=new_activity_payload["time_slot"],
                    title=req.title,
                    description=f"Curated spot: {req.title} at {loc_name}",
                    activity_type=act_type,
                    location_name=loc_name,
                    estimated_cost_inr=cost_val,
                    booking_required=False,
                    is_confirmed=True
                )
                db.add(new_act)
                itin.status = "READY"
                itin.updated_at = now_iso
                db.commit()
                print(f"[DB ITINERARY ADD SUCCESS] Added '{req.title}' to DB trip '{target_trip.id}' Day {day_num} ({new_activity_payload['time_slot']})", flush=True)
        except Exception as db_err:
            db.rollback()
            print(f"[DB ITINERARY ADD WARN] {db_err}", flush=True)

        # 2. Commit to Redis Cache
        itinerary_key = f"trip:itinerary:{target_trip_id}"
        day_key = f"trip:{target_trip_id}:day:{day_num}"
        trip_key = f"trip:{target_trip_id}"
        item_dict = req.dict()
        item_dict["trip_id"] = target_trip_id
        item_dict["day_number"] = day_num
        if day_record:
            item_dict["day_id"] = day_record.id
        item_payload = json.dumps(item_dict)

        try:
            if redis_conn:
                redis_conn.rpush(itinerary_key, item_payload)
                redis_conn.rpush(day_key, item_payload)

                raw_trip_blob = redis_conn.get(trip_key)
                if raw_trip_blob:
                    if isinstance(raw_trip_blob, bytes):
                        raw_trip_blob = raw_trip_blob.decode("utf-8")
                    trip_blob = json.loads(raw_trip_blob)
                    day_str = str(day_num)
                    if "days" not in trip_blob:
                        trip_blob["days"] = {}
                    if day_str not in trip_blob["days"]:
                        trip_blob["days"][day_str] = []
                    trip_blob["days"][day_str].append(new_activity_payload)
                    redis_conn.set(trip_key, json.dumps(trip_blob))

                print(f"[REDIS ITINERARY ADD SUCCESS] Pushed '{req.title}' to Redis key '{day_key}'", flush=True)
        except Exception as e:
            print(f"[REDIS ITINERARY WARN] {e}", flush=True)

        return {
            "status": "success",
            "message": f"Added {req.title} to Day {day_num} ({new_activity_payload['time_slot']})",
            "day_number": day_num,
            "day_id": day_record.id if day_record else None,
            "trip_id": target_trip_id,
            "activity": new_activity_payload
        }

    @router.get("/api/trips/itinerary/{trip_id}")
    def get_trip_itinerary(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        from redis_client import redis_conn
        grouped_days = {}
    
        if redis_conn:
            try:
                for day_idx in range(1, 11):
                    day_key = f"trip:{trip_id}:day:{day_idx}"
                    raw_items = redis_conn.lrange(day_key, 0, -1)
                    if raw_items:
                        parsed_items = []
                        for item in raw_items:
                            if isinstance(item, bytes):
                                item = item.decode("utf-8")
                            parsed_items.append(json.loads(item))
                        grouped_days[str(day_idx)] = parsed_items
            
                if not grouped_days:
                    main_key = f"trip:itinerary:{trip_id}"
                    raw_items = redis_conn.lrange(main_key, 0, -1)
                    if raw_items:
                        for item in raw_items:
                            if isinstance(item, bytes):
                                item = item.decode("utf-8")
                            parsed = json.loads(item)
                            d_num = str(parsed.get("day_number", 1))
                            if d_num not in grouped_days:
                                grouped_days[d_num] = []
                            grouped_days[d_num].append(parsed)
            except Exception as e:
                print(f"⚠️ [REDIS GET ITINERARY WARN] {e}", flush=True)
            
        return {
            "trip_id": trip_id,
            "days": grouped_days
        }

    @router.post("/api/trips/itinerary/swap-options", dependencies=[Depends(ai_trip_limiter)])
    def get_swap_options(req: SwapRecommendationRequest, current_user: AuthUser = Depends(get_user_or_guest),
                         db: Session = Depends(get_db)):
        import open_places
        if open_places.enabled():
            # Opening hours on: the options are built from the user's own activity (its date and slot), never invented.
            if not current_user or current_user.id.startswith("guest_"):
                raise HTTPException(status_code=401, detail="Please sign in to swap activities.")
            owned = find_owned_activity(db, req.activity_id, current_user.id)
            if not owned:
                raise HTTPException(status_code=404, detail="Activity not found")
            return open_swap_options(db, owned[0], owned[1])

        dest_clean = (req.destination or "Jaipur").strip().title()
        title_clean = (req.activity_title or "Activity").strip()
        cat_clean = req.category or "Sights"
        day_num = req.day_number or 1

        prompt = f"""
    You are an expert itinerary planner for {dest_clean}.
    The traveler wants to replace/swap the activity: "{title_clean}" (Category: {cat_clean}) on Day {day_num} of their trip to {dest_clean}.

    Suggest 3 distinct, authentic alternatives strictly located in {dest_clean} that fit into the same time window.
    DO NOT use user GPS or any location outside of {dest_clean}.

    Return strictly valid JSON:
    {{
      "alternatives": [
        {{
          "id": "alt_1",
          "title": "Specific landmark/activity name in {dest_clean}",
          "category": "{cat_clean}",
          "tag": "Must Visit | Cultural | Hidden Gem",
          "duration": "2 hours",
          "cost": 400,
          "location": "Exact area in {dest_clean}",
          "latitude": null,
          "longitude": null,
          "description": "1 crisp sentence why this is a great alternative to {title_clean}."
        }}
      ]
    }}
    Fill latitude and longitude with the place's actual decimal coordinates; keep null when you are not sure.
    """

        try:
            from ai_provider import complete_json
            parsed = json.loads(complete_json(prompt, temperature=0.3, timeout=12))
            if isinstance(parsed, dict) and "alternatives" in parsed:
                return parsed
        except Exception as e:
            print(f"[SWAP OPTIONS AI WARN] {e}", flush=True)

        # No made-up alternatives when every AI provider is down.
        raise HTTPException(status_code=503, detail="Alternatives are unavailable right now. Please try again in a minute.")

    @router.post("/api/trips/itinerary/swap-execute", dependencies=[Depends(ai_trip_limiter)])
    def execute_swap(
        req: ExecuteSwapRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from redis_client import redis_conn
        from models_trip import TripModel
        from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel

        req_trip_id = (req.trip_id or "active_trip").strip()
        target_trip = None

        if req_trip_id and req_trip_id != "active_trip":
            target_trip = db.query(TripModel).filter(TripModel.id == req_trip_id, TripModel.user_id == current_user.id).first()

        if not target_trip:
            target_trip = db.query(TripModel).filter(TripModel.user_id == current_user.id).order_by(TripModel.created_at.desc()).first()

        if not target_trip:
            raise HTTPException(status_code=404, detail="No trip found for authenticated user")

        target_trip_id = target_trip.id
        day_num = req.day_number or 1

        new_act = req.new_activity or {}
        new_title = new_act.get("title", "Alternative Spot")
        new_loc = new_act.get("location", new_act.get("location_name", "City Center"))
        raw_cost = new_act.get("cost") if new_act.get("cost") is not None else new_act.get("estimatedCost")
        try:
            new_cost = int(raw_cost) if raw_cost is not None else None     # unknown (model down): keep the saved cost
        except (TypeError, ValueError):
            new_cost = None
        new_desc = new_act.get("description", f"Authentic experience in {new_loc}")
        new_tag = new_act.get("activityType") or new_act.get("tag", new_act.get("category", "Sights"))
        checked_place = None
        if open_places.enabled():
            # Opening hours (PLAN.md T4): the user's own activity, and the new place must be open at its date and slot.
            owned = find_owned_activity(db, req.old_activity_id, current_user.id)
            if not owned or owned[1].id != target_trip.id:
                raise HTTPException(status_code=404, detail="Activity not found to swap")
            old_row = owned[0]
            old_day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == old_row.day_id).first()
            day_num = old_day.day_number if old_day else day_num
            new_tag = new_act.get("activityType") or old_row.activity_type
            checked_place = open_places.guard_swap(target_trip, old_row, old_day.date if old_day else None,
                                                   {**new_act, "name": new_title, "activityType": new_tag})
            if checked_place is not None:
                new_act = {**new_act, "latitude": checked_place.lat, "longitude": checked_place.lng}
        require_place_in_trip_area(target_trip, new_act.get("latitude"), new_act.get("longitude"))

        # 1. Update PostgreSQL Database
        if target_trip:
            try:
                itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == target_trip.id).first()
                if itin:
                    day_record = db.query(ItineraryDayModel).filter(
                        ItineraryDayModel.itinerary_id == itin.id,
                        ItineraryDayModel.day_number == day_num
                    ).first()

                    if day_record:
                        act_record = db.query(ItineraryActivityModel).filter(
                            ItineraryActivityModel.day_id == day_record.id,
                            ItineraryActivityModel.id == req.old_activity_id
                        ).first()

                        if not act_record and not open_places.enabled():
                            act_record = db.query(ItineraryActivityModel).filter(
                                ItineraryActivityModel.day_id == day_record.id
                            ).first()

                        if act_record:
                            act_record.title = new_title
                            act_record.location_name = new_loc
                            act_record.description = new_desc
                            if new_cost is not None:
                                act_record.estimated_cost_inr = new_cost
                            act_record.activity_type = new_tag
                            open_places.apply_place(act_record, checked_place, act_record.title != new_title)
                            db.commit()
                            print(f"[DB SWAP SUCCESS] Swapped activity in trip '{target_trip.id}' Day {day_num} -> '{new_title}'", flush=True)
            except Exception as db_err:
                db.rollback()
                print(f"[DB SWAP WARN] {db_err}", flush=True)

        # 2. Update Redis Cache
        if redis_conn:
            try:
                day_key = f"trip:{target_trip_id}:day:{day_num}"
                raw_items = redis_conn.lrange(day_key, 0, -1)
                if raw_items:
                    redis_conn.delete(day_key)
                    for item in raw_items:
                        if isinstance(item, bytes):
                            item = item.decode("utf-8")
                        parsed = json.loads(item)
                        if parsed.get("id") == req.old_activity_id or parsed.get("item_id") == req.old_activity_id:
                            parsed["title"] = new_title
                            parsed["location"] = new_loc
                            if new_cost is not None:
                                parsed["cost"] = new_cost
                            parsed["description"] = new_desc
                        redis_conn.rpush(day_key, json.dumps(parsed))
            
                print(f"[REDIS SWAP SUCCESS] Updated Redis day_key '{day_key}'", flush=True)
            except Exception as red_err:
                print(f"[REDIS SWAP WARN] {red_err}", flush=True)

        return {
            "status": "success",
            "message": f"Activity swapped successfully to {new_title}",
            "updated_day": day_num,
            "trip_id": target_trip_id,
            "new_activity": new_act
        }

    @router.get("/api/trips/{trip_id}/itinerary", dependencies=[Depends(general_limiter)])
    def get_itinerary(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        from redis_client import redis_conn
        from models_trip import TripModel
        from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel

        req_trip_id = (trip_id or "active_trip").strip()
        trip = None

        if req_trip_id != "active_trip":
            if not db.query(TripModel.id).filter(TripModel.id.in_([req_trip_id, f"trip_{req_trip_id}"])).first():
                raise_if_trip_failed(req_trip_id, current_user.id)
            trip = verify_trip_ownership(req_trip_id, current_user.id, db)
        else:
            trip = db.query(TripModel).filter(TripModel.user_id == current_user.id).order_by(TripModel.created_at.desc()).first()

        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found or unauthorized access")

        target_trip_id = trip.id

        itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == target_trip_id).first() if target_trip_id else None
        days_data = []

        if itin:
            days_records = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).order_by(ItineraryDayModel.day_number).all()
            acts_by_day = activities_by_day(db, [d.id for d in days_records])
            for d in days_records:
                activities_records = acts_by_day.get(d.id, [])
                activities_data = []
                for a in activities_records:
                    activities_data.append({
                        "id": a.id,
                        "timeSlot": a.time_slot,
                        "title": a.title,
                        "description": a.description,
                        "activityType": a.activity_type,
                        "locationName": a.location_name,
                        "latitude": a.latitude,
                        "longitude": a.longitude,
                        "estimatedCostInr": a.estimated_cost_inr,
                        "bookingRequired": a.booking_required,
                        "isConfirmed": a.is_confirmed,
                        "isDone": bool(a.is_done),
                        "placeId": getattr(a, "place_id", None),
                        "verifyStatus": getattr(a, "verify_status", None),
                        "hoursStatus": getattr(a, "hours_status", None)
                    })

                days_data.append({
                    "id": d.id,
                    "dayNumber": d.day_number,
                    "date": d.date,
                    "title": d.title,
                    "summary": d.summary,
                    "activities": activities_data
                })

        # Redis Fallback / Merge if DB days are empty or for standalone items
        if not days_data and redis_conn:
            try:
                redis_days_map = {}
                for day_idx in range(1, 11):
                    day_key = f"trip:{target_trip_id}:day:{day_idx}"
                    raw_items = redis_conn.lrange(day_key, 0, -1)
                    if raw_items:
                        parsed_activities = []
                        for item in raw_items:
                            if isinstance(item, bytes):
                                item = item.decode("utf-8")
                            parsed = json.loads(item)
                            parsed_activities.append({
                                "id": parsed.get("item_id") or parsed.get("id"),
                                "timeSlot": parsed.get("time_slot") or "Morning",
                                "title": parsed.get("title"),
                                "description": f"Spot: {parsed.get('title')} at {parsed.get('location', '')}",
                                "activityType": parsed.get("tag") or "SIGHTSEEING",
                                "locationName": parsed.get("location"),
                                "estimatedCostInr": 500,
                                "bookingRequired": False,
                                "isConfirmed": True
                            })
                        redis_days_map[day_idx] = parsed_activities

                for d_num, acts in redis_days_map.items():
                    days_data.append({
                        "id": f"redis_day_{d_num}",
                        "dayNumber": d_num,
                        "date": f"Day {d_num}",
                        "title": f"Day {d_num} Schedule",
                        "summary": f"Day {d_num} Planned Activities",
                        "activities": acts
                    })
            except Exception as r_err:
                print(f"⚠️ [GET ITINERARY REDIS WARN] {r_err}", flush=True)

        status_val = (itin.status if itin else (trip.itinerary_status if trip else "READY"))
        return {
            "id": itin.id if itin else f"itin_{target_trip_id}",
            "tripId": target_trip_id,
            "version": itin.version if itin else 1,
            "status": status_val,
            "providerName": itin.provider_name if itin else "HYBRID_PROVIDER",
            "days": days_data
        }

    @router.post("/api/trips/{trip_id}/itinerary/regenerate", status_code=status.HTTP_202_ACCEPTED, dependencies=[Depends(ai_limiter)])
    def regenerate_itinerary(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip = verify_trip_ownership(trip_id, current_user.id, db)
        try:
            _demo.check("itinerary", current_user.id, count=False)
        except _demo.DemoLimitError as err:
            raise HTTPException(status_code=429, detail=str(err))

        trip.itinerary_status = "GENERATING"
        db.commit()

        enqueue_itinerary_generation(trip_id)
        return {"status": "GENERATING", "tripId": trip_id}

    @router.post("/api/ai/concierge/apply-swap", dependencies=[Depends(ai_trip_limiter)])
    @router.post("/api/ai/concierge/swap", dependencies=[Depends(ai_trip_limiter)])
    @router.post("/api/trips/itinerary/swap", dependencies=[Depends(ai_trip_limiter)])
    def apply_concierge_swap_endpoint(
        req: UniversalSwapRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        effective_trip_id = req.trip_id or req.tripId
        effective_act_id = req.activity_id or req.activityId or req.old_activity_id
        rep = req.new_activity or req.replacement or {}
        return process_activity_swap_mutation(
            trip_id=effective_trip_id,
            activity_id=effective_act_id,
            rep_data=rep,
            db=db,
            current_user=current_user
        )

    @router.patch("/api/trips/{trip_id}/itinerary/activities/{activity_id}", dependencies=[Depends(ai_limiter)])
    @router.put("/api/trips/{trip_id}/itinerary/activities/{activity_id}", dependencies=[Depends(ai_limiter)])
    @router.patch("/api/trips/{trip_id}/activities/{activity_id}", dependencies=[Depends(ai_limiter)])
    @router.put("/api/trips/{trip_id}/activities/{activity_id}", dependencies=[Depends(ai_limiter)])
    def patch_itinerary_activity(
        trip_id: str,
        activity_id: str,
        req: ActivityPatchRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        # 1. If replacement or new_activity is provided, route through swap mutation:
        if req.replacement or req.new_activity:
            rep = req.replacement or req.new_activity or {}
            if hasattr(rep, "dict"):
                rep = rep.dict()
            elif hasattr(rep, "model_dump"):
                rep = rep.model_dump()
            else:
                rep = dict(rep)

            if req.isConfirmed is not None and "isConfirmed" not in rep:
                rep["isConfirmed"] = req.isConfirmed
            return process_activity_swap_mutation(
                trip_id=trip_id,
                activity_id=activity_id,
                rep_data=rep,
                db=db,
                current_user=current_user
            )

        # 2. In-place field updates (status toggle, isConfirmed, title, etc.):
        from redis_client import redis_conn
        from models_itinerary import ItineraryActivityModel, ItineraryDayModel
        from models_package import TripExpenseModel

        activity, owned_trip = require_owned_activity(db, activity_id, current_user.id)
        require_replacement_in_trip_area(owned_trip, activity, req.latitude, req.longitude)

        day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == activity.day_id).first()

        # Update isConfirmed / status
        if req.isConfirmed is not None:
            activity.is_confirmed = bool(req.isConfirmed)
        elif req.is_confirmed is not None:
            activity.is_confirmed = bool(req.is_confirmed)
        elif req.status is not None:
            if req.status.upper() in ["COMPLETED", "CONFIRMED", "DONE", "TRUE"]:
                activity.is_confirmed = True
            elif req.status.upper() in ["PENDING", "PLANNED", "FALSE"]:
                activity.is_confirmed = False

        # Optional field edits
        if req.title or req.name:
            activity.title = req.title or req.name
        if req.description is not None:
            activity.description = req.description
        if req.timeSlot or req.time_slot or req.startTime:
            activity.time_slot = req.timeSlot or req.time_slot or req.startTime
        if req.locationName or req.location:
            activity.location_name = req.locationName or req.location
        if req.latitude is not None:
            activity.latitude = float(req.latitude)
        if req.longitude is not None:
            activity.longitude = float(req.longitude)
        if req.estimatedCost is not None:
            activity.estimated_cost_inr = int(req.estimatedCost)
        elif req.estimatedCostInr is not None:
            activity.estimated_cost_inr = int(req.estimatedCostInr)
        if req.activityType:
            activity.activity_type = req.activityType
        if req.bookingRequired is not None:
            activity.booking_required = bool(req.bookingRequired)
        if req.bookingReferenceId or req.booking_reference_id:
            activity.booking_reference_id = req.bookingReferenceId or req.booking_reference_id

        # Update linked expense if cost or title updated
        linked_expense = db.query(TripExpenseModel).filter(
            TripExpenseModel.trip_id == trip_id,
            TripExpenseModel.activity_id == activity.id
        ).first()
        if linked_expense:
            linked_expense.title = f"Activity: {activity.title}"
            linked_expense.amount = float(activity.estimated_cost_inr)

        db.commit()
        db.refresh(activity)

        # Invalidate Redis cache
        if redis_conn:
            try:
                day_num = day.day_number if day else 1
                redis_conn.delete(f"trip:{trip_id}:day:{day_num}")
                redis_conn.delete(f"trip:{trip_id}:summary")
            except Exception:
                pass

        return {
            "status": "SUCCESS",
            "message": f"Activity '{activity.title}' updated successfully",
            "tripId": trip_id,
            "dayId": day.id if day else None,
            "activityId": activity.id,
            "isConfirmed": activity.is_confirmed,
            "updatedActivity": {
                "id": activity.id,
                "timeSlot": activity.time_slot,
                "title": activity.title,
                "description": activity.description,
                "activityType": activity.activity_type,
                "locationName": activity.location_name,
                "latitude": activity.latitude,
                "longitude": activity.longitude,
                "estimatedCostInr": activity.estimated_cost_inr,
                "isConfirmed": activity.is_confirmed,
                "bookingRequired": activity.booking_required,
                "bookingReferenceId": activity.booking_reference_id
            }
        }

    @router.post("/api/trips/{trip_id}/activities/{activity_id}/status", dependencies=[Depends(ai_limiter)])
    @router.patch("/api/trips/{trip_id}/activities/{activity_id}/status", dependencies=[Depends(ai_limiter)])
    @router.post("/api/trips/{trip_id}/activities/{activity_id}/toggle", dependencies=[Depends(ai_limiter)])
    @router.post("/api/trips/{trip_id}/itinerary/activities/{activity_id}/status", dependencies=[Depends(ai_limiter)])
    @router.patch("/api/trips/{trip_id}/itinerary/activities/{activity_id}/status", dependencies=[Depends(ai_limiter)])
    @router.post("/api/trips/{trip_id}/itinerary/activities/{activity_id}/toggle", dependencies=[Depends(ai_limiter)])
    def toggle_activity_status_endpoint(
        trip_id: str,
        activity_id: str,
        payload: Optional[Dict[str, Any]] = None,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        activity, _trip = require_owned_activity(db, activity_id, current_user.id)

        p = payload or {}
        if "isConfirmed" in p:
            activity.is_confirmed = bool(p["isConfirmed"])
        elif "is_confirmed" in p:
            activity.is_confirmed = bool(p["is_confirmed"])
        elif "status" in p and isinstance(p["status"], str):
            activity.is_confirmed = p["status"].upper() in ["COMPLETED", "CONFIRMED", "DONE", "TRUE"]
        else:
            # Toggle current state
            activity.is_confirmed = not activity.is_confirmed

        db.commit()
        db.refresh(activity)

        return {
            "status": "SUCCESS",
            "tripId": trip_id,
            "activityId": activity.id,
            "isConfirmed": activity.is_confirmed,
            "message": f"Activity status updated to {'CONFIRMED/COMPLETED' if activity.is_confirmed else 'PENDING'}"
        }

    @router.post("/api/trips/{trip_id}/itinerary/days/{day_id}/optimize", dependencies=[Depends(ai_limiter)])
    def optimize_day_flow_endpoint(
        trip_id: str,
        day_id: str,
        req: DayOptimizationRequest = DayOptimizationRequest(),
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        try:
            res = optimize_day_flow_service(db, trip_id, day_id, req.goal or "MINIMIZE_TRAVEL_TIME")
            return res
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @router.post("/api/trips/{trip_id}/itinerary/weather-replan", dependencies=[Depends(ai_limiter)])
    def weather_replan_endpoint(
        trip_id: str,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        try:
            res = weather_replan_service(db, trip_id)
            return res
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @router.post("/api/trips/{trip_id}/itinerary/refine", dependencies=[Depends(ai_limiter)])
    def execute_refinements_endpoint(
        trip_id: str,
        req: RefinementExecutionRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        trip_id = verify_trip_ownership(trip_id, current_user.id, db).id
        try:
            res = execute_refinement_actions_service(db, trip_id, req.actions)
            return res
        except PlaceOutsideTripArea:
            raise   # 422 + error_code
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    return router
