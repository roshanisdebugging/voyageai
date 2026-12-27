import json
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from models_trip import TripModel
from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
from models_package import TripTransportModel
from models_place import CityModel
from ai_provider import ai_provider_service


def calculate_day_date(start_date_str: str, day_number: int) -> str:
    """
    Deterministically derives itinerary day date from trip start_date.
    Example: start_date="2026-10-15", day_number=3 -> "2026-10-17"
    """
    try:
        clean_date_str = start_date_str.split('T')[0]
        base_date = datetime.strptime(clean_date_str, "%Y-%m-%d")
        target_date = base_date + timedelta(days=day_number - 1)
        return target_date.strftime("%Y-%m-%d")
    except Exception:
        return start_date_str

def parse_time_to_minutes(time_str: str) -> int:
    """
    Converts time slots ("09:30 AM", "01:00 PM", "18:00") into minutes from midnight for chronological sorting.
    """
    if not time_str:
        return 0
    
    clean_str = time_str.strip().upper()
    
    match_12 = re.search(r'(\d{1,2}):(\d{2})\s*(AM|PM)', clean_str)
    if match_12:
        hours = int(match_12.group(1))
        minutes = int(match_12.group(2))
        period = match_12.group(3)
        if period == "PM" and hours < 12:
            hours += 12
        elif period == "AM" and hours == 12:
            hours = 0
        return hours * 60 + minutes
    
    match_24 = re.search(r'(\d{1,2}):(\d{2})', clean_str)
    if match_24:
        hours = int(match_24.group(1))
        minutes = int(match_24.group(2))
        return hours * 60 + minutes

    if "MORNING" in clean_str or "BREAKFAST" in clean_str:
        return 9 * 60
    if "LUNCH" in clean_str or "AFTERNOON" in clean_str:
        return 13 * 60
    if "SUNSET" in clean_str or "EVENING" in clean_str:
        return 17 * 60 + 30
    if "NIGHT" in clean_str or "DINNER" in clean_str:
        return 20 * 60

    return 12 * 60

# ---------------------------------------------------------------- failure: nothing stale (PLAN.md T7)

FAILED_MARKER_TTL_S = 3600
FAILED_KEY = "trip:{}:failed"
# The worker's last failure per trip (reason, deleted, user_id): read once by worker.py for the FAILED event.
FAILURES: Dict[str, Dict[str, Any]] = {}

FAILURE_MESSAGES = {
    "unreachable": "We couldn't reach the trip planner, so this trip wasn't made or counted. Check your connection and try again.",
    "invalid": "The trip planner couldn't make a valid plan, so this trip wasn't made or counted. Please try again.",
    "no_planner": "Trip planning is being rebuilt and isn't available yet. This trip wasn't made or counted.",
    "error": "Something went wrong while making this trip, so it wasn't made or counted. Please try again.",
}


def delete_trip_rows(db: Session, trip_id: str) -> None:
    """Everything a new trip has (it never became READY): itinerary, days, activities, stays, transport, expenses,
    booking requests, then the trip. Explicit deletes: SQLite (tests) does not cascade."""
    from models_booking import BookingRequestModel
    from models_package import TripExpenseModel, TripStayModel
    for itin in db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id).all():
        day_ids = [d.id for d in db.query(ItineraryDayModel.id).filter(ItineraryDayModel.itinerary_id == itin.id).all()]
        if day_ids:
            db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id.in_(day_ids)).delete(synchronize_session=False)
        db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).delete(synchronize_session=False)
    db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id).delete(synchronize_session=False)
    for model in (TripStayModel, TripTransportModel, TripExpenseModel, BookingRequestModel):
        db.query(model).filter(model.trip_id == trip_id).delete(synchronize_session=False)
    db.query(TripModel).filter(TripModel.id == trip_id).delete(synchronize_session=False)


def mark_failed(trip_id: str, user_id: str, reason: str) -> None:
    try:
        from redis_client import redis_conn
        redis_conn.set(FAILED_KEY.format(trip_id), json.dumps({"reason": reason, "user_id": user_id}),
                       ex=FAILED_MARKER_TTL_S)
    except Exception:
        pass


def failed_marker(trip_id: str, user_id: str) -> Optional[Dict[str, str]]:
    """{reason, message} when this user's new trip failed and was deleted in the last hour; else None."""
    try:
        from redis_client import redis_conn
        raw = redis_conn.get(FAILED_KEY.format(trip_id))
    except Exception:
        return None
    if not raw:
        return None
    try:
        d = json.loads(raw)
    except ValueError:
        return None
    if d.get("user_id") != user_id:
        return None
    reason = d.get("reason") or "error"
    return {"reason": reason, "message": FAILURE_MESSAGES.get(reason, FAILURE_MESSAGES["error"])}


def process_async_itinerary_generation(trip_id: str, db_session_factory):
    """
    The worker's itinerary job. There is no planner at the moment, so every job fails cleanly with "no_planner":
    a new trip is deleted (it was never counted) and leaves the failure marker; a trip that already has an itinerary
    keeps it and is READY again. The reason goes to FAILURES for worker.py's event. Never raises.
    Returns "FAILED", or None if the trip doesn't exist.
    """
    reason = "no_planner"
    owner_id = None
    deleted = False
    db: Session = db_session_factory()
    try:
        trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
        if not trip:
            return None
        owner_id = trip.user_id
        new_trip = db.query(ItineraryModel.id).filter(ItineraryModel.trip_id == trip_id).first() is None
        if new_trip:
            delete_trip_rows(db, trip_id)
        else:
            trip.itinerary_status = "READY"
        db.commit()
        deleted = new_trip
    except Exception as err:
        db.rollback()
        print(f"[ITINERARY ASYNC WARN] cleanup failed trip={trip_id} error={type(err).__name__}", flush=True)
    finally:
        db.close()
    if deleted:
        mark_failed(trip_id, owner_id, reason)
    FAILURES[trip_id] = {"reason": reason, "deleted": deleted, "user_id": owner_id}
    print(f"[TRIP FAILED] trip={trip_id} reason={reason} deleted={deleted}", flush=True)
    return "FAILED"


def optimize_day_flow_service(db: Session, trip_id: str, day_id: str, goal: str = "MINIMIZE_TRAVEL_TIME") -> Dict[str, Any]:
    day = (
        db.query(ItineraryDayModel)
        .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id)
        .filter(ItineraryDayModel.id == day_id, ItineraryModel.trip_id == trip_id)
        .first()
    )
    if not day:
        raise ValueError("Target itinerary day not found")

    activities = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == day_id).all()
    if not activities:
        return {"status": "SUCCESS", "message": "No activities to optimize", "dayId": day_id, "activities": []}

    act_dicts = []
    for a in activities:
        act_dicts.append({
            "id": a.id,
            "timeSlot": a.time_slot,
            "title": a.title,
            "description": a.description,
            "locationName": a.location_name,
            "latitude": a.latitude,
            "longitude": a.longitude,
            "estimatedCostInr": a.estimated_cost_inr
        })

    day_info = {"dayNumber": day.day_number, "date": day.date, "title": day.title}
    optimized_list = ai_provider_service.generate_day_optimization(day_info, act_dicts, goal)

    try:
        for item in optimized_list:
            # The AI returns activity IDs; only accept ones from this day.
            act_rec = db.query(ItineraryActivityModel).filter(
                ItineraryActivityModel.id == item.get("id"), ItineraryActivityModel.day_id == day_id
            ).first()
            if act_rec:
                if item.get("timeSlot"):
                    act_rec.time_slot = item["timeSlot"]
                if item.get("title"):
                    act_rec.title = item["title"]
        db.commit()
    except Exception:
        db.rollback()   # one transaction: a failure leaves the day exactly as it was
        raise

    updated_acts = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == day_id).all()
    result_activities = [
        {
            "id": a.id,
            "timeSlot": a.time_slot,
            "title": a.title,
            "description": a.description,
            "locationName": a.location_name,
            "latitude": a.latitude,
            "longitude": a.longitude,
            "estimatedCostInr": a.estimated_cost_inr
        }
        for a in updated_acts
    ]

    return {
        "status": "SUCCESS",
        "message": f"Day {day.day_number} itinerary optimized for {goal}",
        "dayId": day_id,
        "activities": result_activities
    }

# ---------------- the budget: fitting a generated plan, travel in the plan's cost (budget_guard has the realism check)

def _finite_num(v: Any) -> Optional[float]:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    v = float(v)
    return v if v == v and v not in (float("inf"), float("-inf")) else None


def _place_key(name: Any) -> Optional[str]:
    """'Whitefield, Bengaluru' -> 'whitefield' (the part a route text names); None when too short to match safely."""
    if not isinstance(name, str):
        return None
    key = name.split(",")[0].strip().lower()
    return key if len(key) >= 3 else None


def trip_places(trip: Any, origin_name: Optional[str] = None) -> Dict[str, str]:
    """The names leg_is_local matches route texts against: origin (the starting city), dest, base (a work / event
    trip's base area)."""
    dest = trip.destination if isinstance(getattr(trip, "destination", None), dict) else {}
    base = trip.base_area if isinstance(getattr(trip, "base_area", None), dict) else {}
    places = {"origin": _place_key(origin_name), "dest": _place_key(dest.get("name")), "base": _place_key(base.get("name"))}
    return {k: v for k, v in places.items() if v}


def trip_places_db(db: Session, trip: Any) -> Dict[str, str]:
    origin = None
    if getattr(trip, "origin_city_id", None):
        origin = db.query(CityModel.name).filter(CityModel.id == trip.origin_city_id).scalar()
    return trip_places(trip, origin)


def leg_is_local(mode: Any, frm: Any, to: Any, places: Optional[Dict[str, str]] = None, chosen: bool = False) -> bool:
    """
    True for a ride inside the destination (the airport / station to the base area, a cab around town); False for
    the journey there from the starting city. FLIGHT / TRAIN, and any leg from the starting city, are the journey.
    A leg that names neither: an AI suggestion is the journey (that's what it's asked for, plus one arrival leg);
    a CAB / BUS the user added is a local ride.
    """
    if str(mode or "").strip().upper() in ("FLIGHT", "TRAIN"):
        return False
    places = places or {}
    frm, to = str(frm or "").lower(), str(to or "").lower()
    if places.get("origin") and places["origin"] in frm:
        return False
    if places.get("base") and places["base"] in to:
        return True
    if places.get("dest") and places["dest"] in frm:
        return True
    return chosen


def transport_cost(transports: List[Any], places: Optional[Dict[str, str]] = None) -> int:
    """
    What travel adds to the plan. Everything the user chose (anything not RECOMMENDED / CANCELLED) counts as stored.
    The journey there: a chosen journey leg (leg_is_local) replaces the estimate; without one, the cheapest
    recommended journey option there and back (a stored fare is one way, for the whole group). A local ride the
    user adds never replaces the journey estimate. Same rule as the strip's transportBudgetCost (budgetStrip.ts).
    """
    def fare(t) -> int:
        return max(0, t.estimated_fare or 0)

    def status(t) -> str:
        return (t.status or "").upper()

    chosen = [t for t in transports if status(t) not in ("RECOMMENDED", "CANCELLED")]
    total = sum(fare(t) for t in chosen)
    if any(not leg_is_local(t.transport_type, t.pickup_location, t.dropoff_location, places, chosen=True) for t in chosen):
        return int(total)
    recommended = [t for t in transports if status(t) == "RECOMMENDED"]
    legs = [t for t in recommended if not leg_is_local(t.transport_type, t.pickup_location, t.dropoff_location, places)]
    legs = legs or recommended
    return int(total + (min(fare(t) for t in legs) * 2 if legs else 0))


def trip_transport_cost(db: Session, trip_id: str) -> int:
    trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
    places = trip_places_db(db, trip) if trip else {}
    return transport_cost(db.query(TripTransportModel).filter(TripTransportModel.trip_id == trip_id).all(), places)


def plan_cost(db: Session, trip_id: str) -> Dict[str, int]:
    """The plan's cost against the budget: {activities, transport, total} (same rule as the itinerary page's strip)."""
    acts = (db.query(ItineraryActivityModel.estimated_cost_inr)
            .join(ItineraryDayModel, ItineraryDayModel.id == ItineraryActivityModel.day_id)
            .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id)
            .filter(ItineraryModel.trip_id == trip_id).all())
    activities = int(sum(max(0, row[0] or 0) for row in acts))
    travel = trip_transport_cost(db, trip_id)
    return {"activities": activities, "transport": travel, "total": activities + travel}


def _is_protected(a: ItineraryActivityModel) -> bool:
    """Done or booked activities are never replaced or removed by a rebalance."""
    return bool(a.is_done) or bool(a.booking_reference_id)


def _clean_cost(v: Any) -> Optional[int]:
    """A replacement / new activity's cost as it is checked against the budget and stored: whole rupees, >= 0."""
    cost = _finite_num(v)
    return None if cost is None else max(0, int(cost))


def weather_replan_service(db: Session, trip_id: str, forecast_override: Dict[str, Any] = None) -> Dict[str, Any]:
    trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
    if not trip:
        raise ValueError("Trip not found")

    itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip_id).first()
    if not itin:
        raise ValueError("Itinerary not found for trip")

    if forecast_override:
        forecast = forecast_override
    else:
        from weather_service import get_trip_forecast
        dest = trip.destination if isinstance(trip.destination, dict) else {}
        if dest.get("latitude") is None or dest.get("longitude") is None:
            raise ValueError("This trip's destination has no location, so weather can't be checked.")
        forecast = get_trip_forecast(float(dest["latitude"]), float(dest["longitude"]), trip.start_date, trip.end_date)
        if not forecast["badWeatherDates"]:
            return {
                "status": "NO_CHANGES_NEEDED",
                "forecast": forecast,
                "message": forecast["summary"],
                "recommendations": [],
            }

    days = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).all()
    all_activities = []
    for d in days:
        acts = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == d.id).all()
        for a in acts:
            all_activities.append({
                "id": a.id,
                "dayId": d.id,
                "date": d.date,
                "timeSlot": a.time_slot,
                "title": a.title,
                "description": a.description,
                "locationName": a.location_name,
                "latitude": a.latitude,
                "longitude": a.longitude,
                "estimatedCostInr": a.estimated_cost_inr
            })

    return ai_provider_service.generate_weather_replan(forecast, all_activities)

def execute_refinement_actions_service(db: Session, trip_id: str, actions: List[Dict[str, Any]],
                                       budget_target: Optional[float] = None,
                                       enforce_budget: bool = True) -> Dict[str, Any]:
    """Applies replace / remove actions (the AI assistant's refinements, voice weather replans), all or nothing.
    A batch that would raise the plan's cost (activities + travel, plan_cost) above the trip's budget is refused
    (budget_target: the budget to check against instead); a batch that lowers the cost is always allowed. A change to
    a done / booked activity refuses the batch. enforce_budget=False (a weather replan: an indoor swap for rain is
    about the weather, not money): no budget check, and done / booked activities are skipped instead.
    Budget AI (budget_rebalance.apply) has its own apply with its own checks."""
    trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
    if not trip:
        raise ValueError("Trip not found")

    trip_activity_ids = {
        row[0]
        for row in db.query(ItineraryActivityModel.id)
        .join(ItineraryDayModel, ItineraryDayModel.id == ItineraryActivityModel.day_id)
        .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id)
        .filter(ItineraryModel.trip_id == trip.id)
        .all()
    }

    # Checked for the whole batch before anything changes: a replacement outside the trip's area, or a change to a
    # done / booked activity, refuses all of it.
    from trip_area import require_replacement_in_trip_area
    skipped: set = set()               # done / booked activities a weather replan leaves alone
    new_cost_of: Dict[str, int] = {}   # activity id -> its cost after the batch (the last action on it wins)
    old_cost_of: Dict[str, int] = {}
    for act in actions:
        act_type = act.get("type") or act.get("action")
        target = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == act.get("activityId")).first() \
            if act.get("activityId") in trip_activity_ids else None
        if target is None or act_type not in ("REPLACE_ACTIVITY", "REMOVE_ACTIVITY"):
            continue
        if _is_protected(target):
            if not enforce_budget:
                skipped.add(target.id)
                continue
            raise ValueError(f"'{target.title}' is done or booked, so it can't be changed or removed")
        old_cost_of.setdefault(target.id, max(0, target.estimated_cost_inr or 0))
        if act_type == "REPLACE_ACTIVITY":
            rep = act.get("replacement") or {}
            require_replacement_in_trip_area(trip, target, rep.get("latitude"), rep.get("longitude"))
            new_cost = _clean_cost(rep.get("estimatedCost"))
            if new_cost is not None:
                new_cost_of[target.id] = new_cost
        else:
            new_cost_of[target.id] = 0

    # Strict budget: a batch that adds cost may not take the plan (activities + travel) over the budget.
    delta = sum(c - old_cost_of[aid] for aid, c in new_cost_of.items())
    cap = budget_target if budget_target is not None else _finite_num((trip.budget or {}).get("targetAmount"))
    if enforce_budget and cap and cap > 0 and delta > 0:
        before = plan_cost(db, trip.id)["total"]
        if before + delta > cap:
            raise ValueError(f"This would put the plan ₹{int(before + delta - cap):,} over your ₹{int(cap):,} budget "
                             f"(₹{int(before):,} → ₹{int(before + delta):,}). Choose fewer upgrades or raise the budget.")

    executed_count = 0
    try:
        for act in actions:
            act_type = act.get("type") or act.get("action")
            activity_id = act.get("activityId")
            if activity_id not in trip_activity_ids or activity_id in skipped:
                continue

            if act_type == "REPLACE_ACTIVITY" and activity_id:
                rep = act.get("replacement") or {}
                target_act = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == activity_id).first()
                if target_act:
                    if rep.get("name"):
                        target_act.title = rep["name"]
                    if rep.get("description"):
                        target_act.description = rep["description"]
                    if rep.get("timeSlot"):
                        target_act.time_slot = rep["timeSlot"]
                    if rep.get("locationName"):
                        target_act.location_name = rep["locationName"]
                    if rep.get("latitude") is not None:
                        target_act.latitude = rep["latitude"]
                    if rep.get("longitude") is not None:
                        target_act.longitude = rep["longitude"]
                    new_cost = _clean_cost(rep.get("estimatedCost"))   # the value the budget check used
                    if new_cost is not None:
                        target_act.estimated_cost_inr = new_cost
                    executed_count += 1

            elif act_type == "REMOVE_ACTIVITY" and activity_id:
                db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == activity_id).delete()
                executed_count += 1

        budget = trip.budget if isinstance(trip.budget, dict) else {}
        if executed_count and "autoFit" in budget:   # the generation's fit note no longer describes the plan
            trip.budget = {k: v for k, v in budget.items() if k != "autoFit"}
        db.commit()
    except Exception:
        db.rollback()   # all or nothing
        raise
    print(f"[REFINEMENT EXECUTED] Applied {executed_count} database mutations for trip {trip_id}", flush=True)
    return {
        "status": "SUCCESS",
        "message": f"Successfully applied {executed_count} itinerary refinements to PostgreSQL",
        "executedCount": executed_count
    }


def set_trip_budget_amount(db: Session, trip_id: str, amount: float, *, commit: bool = True) -> Dict[str, Any]:
    """Saves the trip's budget amount (rupees) and the level derived from it, keeping its other budget fields.
    Used by the itinerary page's "Set budget", voice set_trip_budget and Budget AI (budget_rebalance.apply, which passes
    commit=False so the budget and the activity changes are saved in ONE transaction and the caller commits)."""
    trip = db.query(TripModel).filter(TripModel.id == trip_id).first()
    if not trip:
        raise ValueError("Trip not found")
    amount = float(amount)
    from trip_lifecycle import MIN_BUDGET_INR, MAX_BUDGET_INR   # same limits as trip creation
    if not MIN_BUDGET_INR <= amount <= MAX_BUDGET_INR:
        raise ValueError(f"Budget must be between {MIN_BUDGET_INR} and {MAX_BUDGET_INR} rupees")
    import budget_guard   # realistic for this trip (length, group, distance)?
    check = budget_guard.assess_for_trip(db, trip, amount)
    if not check["ok"]:
        raise ValueError(check["message"])
    budget = dict(trip.budget or {})
    budget.pop("autoFit", None)   # the generation's fit note was for the old amount
    budget["targetAmount"] = int(amount) if amount == int(amount) else amount
    budget["reserve"] = budget_guard.reserve_parts_for_trip(trip, amount)   # stays / meals kept when upgrading
    budget.setdefault("currency", "INR")
    # The level follows the amount, as at trip creation (per person per day; a child counts as half).
    from trip_lifecycle import budget_level_for
    travelers = trip.travelers or []
    children = sum(1 for t in travelers if isinstance(t, dict) and str(t.get("type") or "").upper() == "CHILD")
    adults = max(1, len(travelers) - children)
    budget["level"] = budget_level_for(amount, int(trip.total_days or 1), adults, children)
    try:
        trip.budget = budget
        if commit:
            db.commit()
    except Exception:
        db.rollback()
        raise
    return budget
