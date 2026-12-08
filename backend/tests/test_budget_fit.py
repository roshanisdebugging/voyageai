"""
Strict budget (itinerary_service): the plan's cost counts travel there and back (a local ride never replaces the
journey; an event trip's airport cab is not the journey), a refinement batch never takes the plan over the budget
(the cost checked is the cost saved), a weather replan is exempt, and a generated plan is fitted to the budget
(fit_plan_to_budget), with the prompt and cache-key rules. Budget AI's own engine is in test_budget_rebalance.
SQLite, mock AI provider. Run from backend/: python -m tests.test_budget_fit
"""
import json
import os
import sys
import tempfile
import uuid
from pathlib import Path
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ.pop("TRIP_AREA_RADIUS_KM", None)

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'budget_fit.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import main  # noqa: E402,F401  (registers every table)
import itinerary_service as svc  # noqa: E402
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from trip_area import PlaceOutsideTripArea  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


NOW = "2026-01-01T00:00:00Z"
JAIPUR = (26.91, 75.79)
BIHAR = (26.3537, 86.0718)   # far outside a Jaipur trip


def seed(budget, plan=None):
    """Jaipur trip with a 3-day plan costing ₹3,000. Returns (trip_id, {title: activity_id}, [day_ids])."""
    plan = plan or [
        [("Amber Fort", "09:30 AM", 500), ("City Palace Lunch", "01:00 PM", 300)],
        [("Calangute Beach", "10:00 AM", 900), ("Hotel Spa", "03:00 PM", 1200)],
        [("Local Market", "11:00 AM", 100)],
    ]
    tid = f"trip_{uuid.uuid4().hex[:8]}"
    ids, day_ids = {}, []
    with database.SessionLocal() as db:
        db.add(TripModel(id=tid, user_id="usr_rb", title="Jaipur trip", start_date="2027-01-10", end_date="2027-01-12",
                         total_days=3, destination_json=json.dumps({"name": "Jaipur", "latitude": JAIPUR[0], "longitude": JAIPUR[1]}),
                         travelers_json="[]", budget_json=json.dumps({"targetAmount": budget} if budget else {}),
                         created_at=NOW, updated_at=NOW))
        iid = f"it_{uuid.uuid4().hex[:8]}"
        db.add(ItineraryModel(id=iid, trip_id=tid, created_at=NOW, updated_at=NOW))
        for n, acts in enumerate(plan, start=1):
            did = f"day_{uuid.uuid4().hex[:8]}"
            day_ids.append(did)
            db.add(ItineraryDayModel(id=did, itinerary_id=iid, day_number=n, date=f"2027-01-{9 + n:02d}", title=f"Day {n}"))
            for title, slot, cost in acts:
                aid = f"act_{uuid.uuid4().hex[:8]}"
                ids[title] = aid
                db.add(ItineraryActivityModel(id=aid, day_id=did, time_slot=slot, title=title, location_name="Jaipur",
                                              latitude=JAIPUR[0] + n / 100, longitude=JAIPUR[1], estimated_cost_inr=cost))
        db.commit()
    return tid, ids, day_ids


def rows(trip_id):
    with database.SessionLocal() as db:
        return sorted((a.title, a.estimated_cost_inr) for a in db.query(ItineraryActivityModel)
                      .join(ItineraryDayModel, ItineraryDayModel.id == ItineraryActivityModel.day_id)
                      .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id)
                      .filter(ItineraryModel.trip_id == trip_id).all())


def execute(trip_id, actions):
    with database.SessionLocal() as db:
        return svc.execute_refinement_actions_service(db, trip_id, actions)


def set_fields(activity_id, **fields):
    with database.SessionLocal() as db:
        db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == activity_id).update(fields)
        db.commit()

# ---------------- strict budget: travel counts, nothing goes over, the generated plan is fitted

from models_package import TripTransportModel  # noqa: E402
from schemas_itinerary import GeneratedItinerarySchema  # noqa: E402


def add_transport(trip_id, fare, status="RECOMMENDED", mode="TRAIN", frm="A", to="B"):
    with database.SessionLocal() as db:
        db.add(TripTransportModel(id=f"trn_{uuid.uuid4().hex[:8]}", trip_id=trip_id, transport_type=mode,
                                  provider_name=mode, pickup_location=frm, dropoff_location=to, pickup_time=NOW,
                                  estimated_fare=fare, status=status, created_at=NOW, updated_at=NOW))
        db.commit()


def cost_of(trip_id):
    with database.SessionLocal() as db:
        return svc.plan_cost(db, trip_id)


T20, A20, D20 = seed(10000)
add_transport(T20, 1500)
add_transport(T20, 900)
check("plan cost: activities + the cheapest recommended travel there and back",
      cost_of(T20) == {"activities": 3000, "transport": 1800, "total": 4800}, cost_of(T20))
add_transport(T20, 2500, status="SELECTED")
check("plan cost: a chosen transport replaces the recommended estimate, as stored",
      cost_of(T20)["transport"] == 2500 and cost_of(T20)["total"] == 5500, cost_of(T20))

T20b, _, _ = seed(20000)
add_transport(T20b, 4000)                                                        # train there: ₹8,000 both ways
add_transport(T20b, 300, status="SELECTED", mode="CAB", frm="Hotel", to="Amber Fort")
check("plan cost: a local cab the user adds is on top of the train round trip, never instead of it",
      cost_of(T20b)["transport"] == 8300, cost_of(T20b))

# An event trip: the AI also suggests the cab from the airport to the base area (PURPOSE RULES H).
places = svc.trip_places(type("T", (), {"destination": {"name": "Bengaluru"}, "base_area": {"name": "Whitefield, Bengaluru"}})(),
                         "Kolkata")
legs = [type("L", (), dict(status="RECOMMENDED", transport_type=m, pickup_location=f, dropoff_location=t, estimated_fare=fare))()
        for m, f, t, fare in (("FLIGHT", "Kolkata (CCU)", "Bengaluru (BLR)", 6000),
                              ("CAB", "Kempegowda Airport, Bengaluru", "Whitefield", 700))]
check("transport cost: the arrival cab is not taken as the trip's travel", svc.transport_cost(legs, places) == 12000,
      svc.transport_cost(legs, places))
check("transport cost: with only the arrival leg (no starting city), that leg there and back, as before",
      svc.transport_cost(legs[1:], places) == 1400)

T23, A23, D23 = seed(4000)   # 3,000 planned
upgrade = [{"type": "REPLACE_ACTIVITY", "activityId": A23["Local Market"], "replacement": {"name": "Gem tour", "estimatedCost": 1600}}]
try:
    execute(T23, upgrade)
    refused = None
except ValueError as err:
    refused = str(err)
check("apply: a batch that takes the plan over the budget is refused, nothing changes",
      refused and "₹500 over your ₹4,000 budget" in refused and ("Local Market", 100) in rows(T23), refused)
cheaper = [{"type": "REPLACE_ACTIVITY", "activityId": A23["Hotel Spa"], "replacement": {"name": "Garden walk", "estimatedCost": 0}}]
check("apply: a batch that lowers the cost is allowed", execute(T23, cheaper)["executedCount"] == 1 and
      ("Garden walk", 0) in rows(T23), rows(T23))
with database.SessionLocal() as db:
    out = svc.execute_refinement_actions_service(db, T23, upgrade, budget_target=10000)
check("apply: with a higher budget_target the same upgrade goes through", out["executedCount"] == 1)

T24, A24, _ = seed(3000)   # exactly at budget
for bad_cost in ("50000", -500):
    before = rows(T24)
    execute(T24, [{"type": "REPLACE_ACTIVITY", "activityId": A24["Amber Fort"], "replacement": {"name": "Sneaky", "estimatedCost": bad_cost}}])
    stored = dict(rows(T24)).get("Sneaky")
    check(f"apply: a replacement cost of {bad_cost!r} is stored as the budget check saw it (never raw)",
          stored in (500, 0) and sum(c for _, c in rows(T24)) <= 3000, rows(T24))
    set_fields(A24["Amber Fort"], title="Amber Fort", estimated_cost_inr=500)

T25, A25, _ = seed(3000)   # at budget, one booked stop: a rain replan still applies the indoor swaps
set_fields(A25["Calangute Beach"], booking_reference_id="BK7")
rain = [{"type": "REPLACE_ACTIVITY", "activityId": A25["Local Market"], "replacement": {"name": "Museum", "estimatedCost": 400}},
        {"type": "REPLACE_ACTIVITY", "activityId": A25["Calangute Beach"], "replacement": {"name": "Mall", "estimatedCost": 0}}]
with database.SessionLocal() as db:
    out = svc.execute_refinement_actions_service(db, T25, rain, enforce_budget=False)
check("weather replan: over the budget and touching a booked stop still applies the rest; the booked one is left",
      out["executedCount"] == 1 and ("Museum", 400) in rows(T25) and ("Calangute Beach", 900) in rows(T25), rows(T25))
try:
    execute(T25, [{"type": "REPLACE_ACTIVITY", "activityId": A25["Amber Fort"], "replacement": {"name": "Pricier", "estimatedCost": 900}}])
    refused = False
except ValueError:
    refused = True
check("budget rebalance / other refinements are still capped", refused)


def plan(days, transports=()):
    return GeneratedItinerarySchema.model_validate({
        "title": "t",
        "days": [{"dayNumber": n, "date": "2027-01-10", "title": f"D{n}", "summary": "",
                  "activities": [{"timeSlot": slot, "title": title, "description": "", "activityType": "SIGHTSEEING",
                                  "locationName": f"{title} place", "estimatedCostInr": cost, **extra}
                                 for title, slot, cost, *rest in acts for extra in [rest[0] if rest else {}]]}
                 for n, acts in enumerate(days, start=1)],
        "transportSuggestions": [{"mode": m, "description": m, "fromLocation": "A", "toLocation": "B",
                                  "estimatedFareInr": f} for m, f in transports],
    })


def acts_of(schema):
    return [[a.title for a in d.activities] for d in schema.days]


p1 = plan([[("Fort", "09:00 AM", 3000), ("Lunch", "01:00 PM", 800)], [("Museum", "10:00 AM", 500), ("Spa", "03:00 PM", 4000)]])
note = svc.fit_plan_to_budget(p1, 5000, 2)
check("fit: the most expensive stops go first, cheaper ones come back, total <= budget",
      acts_of(p1) == [["Fort", "Lunch"], ["Museum"]] and note["fits"] and note["total"] == 4300 and note["removed"] == 1
      and note["saved"] == 4000, (acts_of(p1), note))

p2 = plan([[("Fort", "09:00 AM", 3000)], [("Spa", "03:00 PM", 4000)]])
note = svc.fit_plan_to_budget(p2, 2000, 2)
check("fit: a day always keeps one activity; if that can't fit it says how much over",
      acts_of(p2) == [["Fort"], ["Spa"]] and note["fits"] is False and note["over"] == 5000, note)

p3 = plan([[("Fort", "09:00 AM", 1000), ("Lunch", "01:00 PM", 500)]], transports=[("FLIGHT", 6000), ("TRAIN", 700), ("BUS", 400)])
note = svc.fit_plan_to_budget(p3, 6000, 2)   # round trips for 2: flight 24,000, train 2,800, bus 1,600
check("fit: travel too dear for the budget is dropped; the cheapest round trip is reserved",
      [s.mode for s in p3.transportSuggestions] == ["TRAIN", "BUS"] and note["travel"] == 1600
      and note["droppedTransport"] == 1 and note["total"] == 3100 and note["fits"], note)

p4 = plan([[("Fort", "09:00 AM", 1000)]], transports=[("FLIGHT", 9000)])
note = svc.fit_plan_to_budget(p4, 5000, 1)
check("fit: when no travel fits, the cheapest is kept and the plan is flagged over",
      len(p4.transportSuggestions) == 1 and note["fits"] is False and note["over"] == 18000 + 1000 - 5000, note)

p5 = plan([[("Check in: Hotel near X", "02:00 PM", 9000, {"planSlot": "STAY"}), ("Dinner", "08:00 PM", 2000)]])
note = svc.fit_plan_to_budget(p5, 9500, 1, purpose_type="business")
check("fit: a work trip's stay block is never removed", acts_of(p5) == [["Check in: Hotel near X"]], acts_of(p5))

p6 = plan([[("Expo", "10:00 AM", 2000)]], transports=[("FLIGHT", 6000), ("CAB", 700)])
p6.transportSuggestions[1].fromLocation, p6.transportSuggestions[1].toLocation = "Bengaluru airport", "Whitefield"
note = svc.fit_plan_to_budget(p6, 30000, 1, purpose_type="event", transport_limit=4,
                              places={"origin": "kolkata", "dest": "bengaluru", "base": "whitefield"})
check("fit: an event trip's travel is the flight there and back, not the airport cab", note["travel"] == 12000
      and len(p6.transportSuggestions) == 2, note)

check("prompt: costs are for the whole group and the activity total is a hard cap after travel",
      all(t in svc.construct_ai_prompt({"destination": {"name": "Jaipur"}, "totalDays": 2, "adultsCount": 3,
                                         "budget": {"level": "BUDGET", "targetAmount": 20000}, "travelReserve": 2000})
          for t in ("for the whole group (3 adults), not per person", "at most ₹18,000", "₹2,000 of the ₹20,000 budget")))
ramp_prompt = svc.construct_ai_prompt({"destination": {"name": "Jaipur"}, "totalDays": 3, "adultsCount": 2,
                                       "budget": {"level": "PREMIUM", "targetAmount": 60000},
                                       "travelReserve": 2000, "stayReserve": 28000})
check("prompt: with room, aims for a target band after the stay / meals reserve and asks for paid experiences",
      "₹28,000 of the budget is kept for stays and everyday meals" in ramp_prompt
      and "about ₹24,000 to ₹30,000" in ramp_prompt and "paid experiences" in ramp_prompt
      and "The budget is tight" not in ramp_prompt, ramp_prompt[-700:])
tight_prompt = svc.construct_ai_prompt({"destination": {"name": "Jaipur"}, "totalDays": 3, "adultsCount": 2,
                                        "budget": {"level": "BUDGET", "targetAmount": 12000},
                                        "travelReserve": 2000, "stayReserve": 9000})   # ₹1,000 left: tight
check("prompt: a tight budget keeps the free / low-cost wording and no target band",
      "The budget is tight" in tight_prompt and "USE THE BUDGET WELL" not in tight_prompt)
check("cache key part: differs by group size and by budget per person per day",
      len({svc.budget_cache_part(20000, 2, 2, 0), svc.budget_cache_part(20000, 2, 4, 0),
           svc.budget_cache_part(80000, 2, 2, 0)}) == 3)

print(f"\n{sum(results)}/{len(results)} passed", flush=True)
sys.exit(0 if all(results) else 1)
