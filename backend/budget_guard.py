"""
Is a budget amount realistic for this trip? Checked before any AI call (trip creation, "Set budget", voice, the
wizard's live check via POST /api/budget/check), so ₹10 or ₹100 crore gets a clear message instead of a plan.

Pure functions: the numbers come from the trip's length, group and the distance from the starting city.
  floor          the cheapest version that can exist: ₹1,000 per person per day + the cheapest fares there and back
  comfortableMin the BUDGET-tier edge (₹2,500 per person per day) + the cheapest fares
  ceiling        the most this trip can sensibly use: ₹1,50,000 per person per day + top-end fares there and back
Verdicts: TOO_LOW (blocked), TIGHT (allowed, note), OK, HIGH (allowed, note), TOO_HIGH (blocked).
The fixed MIN_BUDGET_INR / MAX_BUDGET_INR stay as hard limits on top.
A child counts as half a person for daily costs (as in trip_lifecycle.budget_level_for) and as a full seat for fares.
"""
import math
from typing import Any, Dict, Optional, Tuple

FLOOR_PER_PERSON_DAY = 1_000
COMFORT_PER_PERSON_DAY = 2_500
TYPICAL_MAX_PER_PERSON_DAY = 12_000        # the LUXURY-tier edge: a "did you mean" guess is never above it
CEILING_PER_PERSON_DAY = 150_000
ROAD_FACTOR = 1.25                         # straight line -> road / rail distance
CHEAP_FARE_PER_KM, CHEAP_FARE_MIN = 0.6, 150          # sleeper train / bus, per seat, one way
TOP_FARE_PER_KM, TOP_FARE_MIN = 12.0, 6_000           # business class / private cab, per seat, one way
TOO_HIGH_FACTOR = 3                        # above 3x the ceiling is blocked

BLOCKING = ("TOO_LOW", "TOO_HIGH")

LatLng = Optional[Tuple[float, float]]


def _latlng(place: Any) -> LatLng:
    """(lat, lng) from a {"latitude", "longitude"} dict or a pair; None when missing or not a real coordinate."""
    if place is None:
        return None
    try:
        if isinstance(place, dict):
            lat, lng = float(place.get("latitude")), float(place.get("longitude"))
        else:
            lat, lng = float(place[0]), float(place[1])
    except (TypeError, ValueError, IndexError, KeyError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lng) and -90 <= lat <= 90 and -180 <= lng <= 180):
        return None
    if lat == 0 and lng == 0:
        return None
    return lat, lng


def travel_km(origin: Any, dest: Any) -> float:
    """Road / rail distance estimate between two places (0 when either is unknown)."""
    a, b = _latlng(origin), _latlng(dest)
    if a is None or b is None:
        return 0.0
    lat1, lng1, lat2, lng2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(h))) * ROAD_FACTOR


LOCAL_TRIP_MAX_KM = 150      # same-named places farther apart than this are different towns


def is_local_trip(origin: Any, dest: Any) -> bool:
    """The starting city IS the destination ("Goa se Goa"): no journey there, so no transport and no travel money."""
    if not isinstance(origin, dict) or not isinstance(dest, dict):
        return False
    from voice.draft import same_place     # lazy: voice.draft imports trip_lifecycle
    return same_place(origin, dest) and travel_km(origin, dest) <= LOCAL_TRIP_MAX_KM


def cheapest_round_trip(origin: Any, dest: Any, heads: int) -> int:
    """The cheapest likely fare there and back for the whole group (0 with no starting city, or a local trip)."""
    km = travel_km(origin, dest)
    if km <= 0 or is_local_trip(origin, dest):
        return 0
    return int(round(max(CHEAP_FARE_MIN, CHEAP_FARE_PER_KM * km) * max(1, heads) * 2))


def _top_round_trip(origin: Any, dest: Any, heads: int) -> int:
    km = travel_km(origin, dest)
    if km <= 0:
        return 0
    return int(round(max(TOP_FARE_MIN, TOP_FARE_PER_KM * km) * max(1, heads) * 2))


def _step(n: float) -> int:
    return 100 if n < 100_000 else 1_000 if n < 1_000_000 else 10_000


def nice_up(n: float) -> int:
    """Rounds up to a figure that reads well: ₹13,080 -> ₹13,100, ₹4,52,300 -> ₹4,53,000."""
    s = _step(n)
    return int(math.ceil(n / s) * s)


def nice_down(n: float) -> int:
    s = _step(n)
    return int(math.floor(n / s) * s)


def inr(n: float) -> str:
    """₹ with Indian digit grouping: 1234567 -> ₹12,34,567."""
    n = int(round(n))
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        s = ",".join(groups + [tail])
    return ("-" if n < 0 else "") + "₹" + s


def _who(days: int, adults: int, children: int) -> str:
    people = f"{adults} adult{'s' if adults != 1 else ''}"
    if children:
        people += f" and {children} child{'ren' if children != 1 else ''}"
    return f"a {days}-day trip for {people}"


def trip_bounds(days: int, adults: int, children: int, origin: Any = None, dest: Any = None) -> Dict[str, int]:
    """floor / comfortableMin / ceiling (rupees, the whole group) and the cheapest round trip they include."""
    days = max(1, int(days or 1))
    adults = max(1, int(adults or 1))
    children = max(0, int(children or 0))
    people = adults + 0.5 * children
    heads = adults + children
    fares_low = cheapest_round_trip(origin, dest, heads)
    fares_high = _top_round_trip(origin, dest, heads)
    return {
        "floor": nice_up(FLOOR_PER_PERSON_DAY * people * days + fares_low),
        "comfortableMin": nice_up(COMFORT_PER_PERSON_DAY * people * days + fares_low),
        "ceiling": nice_down(CEILING_PER_PERSON_DAY * people * days + fares_high),
        "typicalMax": nice_down(TYPICAL_MAX_PER_PERSON_DAY * people * days + fares_low),
        "travelReserve": fares_low,
    }


def _typo_suggestion(amount: float, lo: float, hi: float) -> Optional[int]:
    """A likely slip ("10" meant 10 thousand, one zero too many...) that lands in lo..hi, most likely first."""
    if amount <= 0:
        return None
    for factor in (1_000, 100_000, 10, 100, 0.1, 0.01, 0.001):
        candidate = amount * factor
        if lo <= candidate <= hi and candidate == int(candidate):
            return int(candidate)
    return None


def assess_budget(amount: Any, days: int, adults: int, children: int = 0, origin: Any = None, dest: Any = None,
                  min_inr: Optional[int] = None, max_inr: Optional[int] = None) -> Dict[str, Any]:
    """
    -> {verdict, ok, message, floor, comfortableMin, ceiling, travelReserve, suggestedAmount}
    ok is False only for TOO_LOW / TOO_HIGH (the caller refuses the amount and shows message).
    message is "" for OK, a short note for TIGHT / HIGH.
    """
    if min_inr is None or max_inr is None:
        from trip_lifecycle import MAX_BUDGET_INR, MIN_BUDGET_INR
        min_inr = MIN_BUDGET_INR if min_inr is None else min_inr
        max_inr = MAX_BUDGET_INR if max_inr is None else max_inr
    bounds = trip_bounds(days, adults, children, origin, dest)
    floor = max(bounds["floor"], int(min_inr))
    comfortable = max(bounds["comfortableMin"], floor)
    ceiling = max(min(bounds["ceiling"], int(max_inr)), comfortable)
    blocked_above = min(TOO_HIGH_FACTOR * ceiling, int(max_inr))
    typical_max = max(min(bounds["typicalMax"], ceiling), comfortable)   # where a slip of the zeros probably meant
    out: Dict[str, Any] = {"floor": floor, "comfortableMin": comfortable, "ceiling": ceiling,
                           "travelReserve": bounds["travelReserve"], "suggestedAmount": None}
    who = _who(max(1, int(days or 1)), max(1, int(adults or 1)), max(0, int(children or 0)))
    travel = " and travel there and back" if bounds["travelReserve"] else ""

    try:
        value = float(amount)
    except (TypeError, ValueError):
        value = float("nan")
    if not math.isfinite(value) or value <= 0:
        out.update(verdict="TOO_LOW", ok=False,
                   message=f"Enter the budget in rupees. {who[0].upper() + who[1:]} needs at least {inr(floor)}.")
        return out

    if value < floor:
        hint = _typo_suggestion(value, comfortable, typical_max)
        out.update(verdict="TOO_LOW", ok=False, suggestedAmount=hint or comfortable,
                   message=(f"{inr(value)} can't cover {who}. Even the cheapest version (basic stays, local food{travel}) "
                            f"needs about {inr(floor)}; {inr(comfortable)} or more gives a comfortable plan."
                            + (f" Did you mean {inr(hint)}?" if hint else "")))
        return out
    if value > blocked_above:
        hint = _typo_suggestion(value, comfortable, typical_max)
        out.update(verdict="TOO_HIGH", ok=False, suggestedAmount=hint,
                   message=(f"{inr(value)} is far more than {who} can use; even a top-end luxury trip comes to about "
                            f"{inr(ceiling)}. Enter a budget between {inr(floor)} and {inr(ceiling)}."
                            + (f" Did you mean {inr(hint)}?" if hint else "")))
        return out
    if value < comfortable:
        out.update(verdict="TIGHT", ok=True,
                   message=f"A tight budget: the plan will be mostly free sights and street food ({inr(comfortable)} or "
                           f"more gives more choice).")
        return out
    if value > ceiling:
        out.update(verdict="HIGH", ok=True,
                   message=f"That's more than {who} usually uses (a top-end trip is about {inr(ceiling)}). "
                           f"We'll plan a luxury trip; expect money left over.")
        return out
    out.update(verdict="OK", ok=True, message="")
    return out


def assess_for_trip(db, trip, amount: Any) -> Dict[str, Any]:
    """assess_budget with a saved trip's own days, travellers, starting city and destination."""
    from models_place import CityModel
    adults, children = trip_heads(trip)
    origin = None
    if getattr(trip, "origin_city_id", None):
        city = db.query(CityModel).filter(CityModel.id == trip.origin_city_id).first()
        if city is not None:
            origin = (city.latitude, city.longitude)
    dest = trip.destination if isinstance(trip.destination, dict) else None
    return assess_budget(amount, int(trip.total_days or 1), adults, children, origin, dest)


def trip_heads(trip) -> Tuple[int, int]:
    """(adults, children) of a saved trip; at least one adult."""
    travelers = trip.travelers or []
    children = sum(1 for t in travelers if isinstance(t, dict) and str(t.get("type") or "").upper() == "CHILD")
    return max(1, len(travelers) - children), children


# ---------------- ramp-up: what to keep for stays and everyday meals (hotels have no price in the plan)

# (room per night, meals per person per day) by budget tier (trip_lifecycle.budget_level_for)
STAY_MEAL_RATES = {
    "BUDGET": (1_500, 400),
    "MODERATE": (3_500, 900),
    "PREMIUM": (8_000, 2_000),
    "LUXURY": (20_000, 4_000),
}


def stay_meal_parts(amount: float, days: int, adults: int, children: int = 0) -> Tuple[int, int]:
    """(stays, meals) in rupees for the trip's budget tier: rooms = ceil(adults / 2) (children share) x (days - 1)
    nights; meals = per person per day (a child counts as half) x days. The tier follows the amount."""
    from trip_lifecycle import budget_level_for
    days = max(1, int(days or 1))
    adults = max(1, int(adults or 1))
    children = max(0, int(children or 0))
    if not amount or amount <= 0:
        return 0, 0
    room_rate, meal_rate = STAY_MEAL_RATES.get(budget_level_for(float(amount), days, adults, children),
                                               STAY_MEAL_RATES["MODERATE"])
    return (int(room_rate * math.ceil(adults / 2) * (days - 1)),
            int(round(meal_rate * (adults + 0.5 * children) * days)))


def stay_meal_reserve(amount: float, days: int, adults: int, children: int = 0, dining_planned: float = 0) -> int:
    """Rupees of the budget kept for stays and everyday meals when ramping up activities. Only a target: the plan is
    never trimmed for it. Meals already in the plan as DINING activities are not counted twice."""
    stays, meals = stay_meal_parts(amount, days, adults, children)
    return combine_reserve(stays, meals, dining_planned)


def combine_reserve(stays: float, meals: float, dining_planned: float = 0) -> int:
    """stays + the meals not already planned as DINING activities (frontend: budgetStrip.rampReserve)."""
    return int(max(0, stays or 0) + max(0.0, (meals or 0) - max(0.0, float(dining_planned or 0))))


def spend_target(amount: float, travel: float, reserve: float) -> int:
    """What the activities should aim for: the budget less travel and the stay / meals reserve (never below 0)."""
    return int(max(0, (amount or 0) - (travel or 0) - (reserve or 0)))


def reserve_parts_for_trip(trip, amount: float) -> Dict[str, int]:
    """{"stays", "meals"} for a saved trip, stored in trip.budget["reserve"] for the itinerary page."""
    adults, children = trip_heads(trip)
    stays, meals = stay_meal_parts(amount, int(trip.total_days or 1), adults, children)
    return {"stays": stays, "meals": meals}


def reserve_for_plan(trip, amount: float, dining_planned: float = 0) -> int:
    """stay_meal_reserve for a saved trip and the DINING already in its plan."""
    adults, children = trip_heads(trip)
    return stay_meal_reserve(amount, int(trip.total_days or 1), adults, children, dining_planned)
