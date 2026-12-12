"""
Remove an activity (swap_service.remove, DELETE /api/itinerary/{id}/slots/{slot_id}) and its undo. Same harness as
test_swap_alternatives: throwaway SQLite (foreign keys ON, so ON DELETE SET NULL really runs), in-memory fake Redis,
injected place pool. No network, no model call.

  - remove then undo restores the plan exactly, every column of every row, byte for byte
  - removing the last stop of a day leaves a valid empty day (the day row stays, totals and loaders still work)
  - a pinned stop (done, booked/confirmed, transit, a checked plan) can't be removed: 409 slot_pinned, nothing changes
  - headroom grows by exactly the removed stop's cost
  - what pointed at the stop (an expense) points at it again after Undo
  - the later stops are re-timed the way a swap re-times them (never earlier, warnings not drops)
  - REGRESSION: a swap still works on a day that had a stop removed, and undo unwinds both in order
Run from backend/: python -m tests.test_remove_slot
"""

import json
import os
import random
import sys
import tempfile
import uuid
from datetime import timedelta
from pathlib import Path

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'remove.db')}", connect_args={"check_same_thread": False})
from sqlalchemy import text  # noqa: E402

database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import models_db  # noqa: E402,F401
import models_itinerary as MI  # noqa: E402
import models_place  # noqa: E402,F401
import models_package  # noqa: E402,F401
import models_trip  # noqa: E402
import open_places as OP  # noqa: E402
import restaurant_ranking as RR  # noqa: E402
import swap_engine as E  # noqa: E402
import swap_service as S  # noqa: E402
from trip_lifecycle import today_ist  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


class FakeRedis:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def setex(self, k, ttl, v):
        self.d[k] = v




USER = "user_swap_test"
TODAY = today_ist()
DEST = {"name": "Goa", "city": "Goa", "country": "India", "latitude": 15.4909, "longitude": 73.8278}
WIDE = [[(8 * 60, 22 * 60)] for _ in range(7)]
MORNING_ONLY = [[(9 * 60, 12 * 60)] for _ in range(7)]
EVENING_ONLY = [[(17 * 60, 23 * 60)] for _ in range(7)]


def place(ref, name, lat, lng, types, rating, week=None):
    return OP.OpenPlace(ref=ref, place_id=f"gp_{ref}", name=name, lat=lat, lng=lng, types=types, rating=rating,
                        week=week or WIDE)


POOL = [
    place("P01", "Fort Aguada", 15.4920, 73.7731, ["tourist_attraction", "historical_landmark"], 4.5),
    place("P02", "Basilica of Bom Jesus", 15.5009, 73.9116, ["church", "tourist_attraction"], 4.6),
    place("P03", "Chapora Fort", 15.6053, 73.7367, ["tourist_attraction", "historical_landmark"], 4.4),
    place("P04", "Dudhsagar Falls Trek", 15.3144, 74.3143, ["adventure_sports_center", "natural_feature"], 4.7),
    place("P05", "Goa State Museum", 15.4989, 73.8278, ["museum"], 4.1),
    place("P06", "Miramar Beach", 15.4807, 73.8092, ["beach"], 4.2),
    place("P07", "Spice Plantation Tour", 15.4480, 74.0140, ["tourist_attraction", "park"], 4.5),
    place("P08", "Sunset Cruise on the Mandovi", 15.5008, 73.8268, ["tourist_attraction"], 4.3),
    place("P09", "Arpora Night Club", 15.5430, 73.7640, ["night_club"], 4.4),
    place("P10", "Morning Market (closed by noon)", 15.4990, 73.8300, ["market", "tourist_attraction"], 4.8, MORNING_ONLY),
    place("P11", "Anjuna Flea Garden", 15.5736, 73.7413, ["park"], 4.0),
    place("P12", "Reis Magos Fort", 15.5088, 73.8087, ["tourist_attraction", "historical_landmark"], 4.2),
    place("P13", "Parasailing at Miramar", 15.4812, 73.8100, ["adventure_sports_center"], 4.4),
    place("P14", "Aguada Heritage Spa", 15.4950, 73.7760, ["spa"], 4.6),
    place("R01", "Gunpowder Veg Kitchen", 15.5000, 73.8280, ["vegetarian_restaurant", "restaurant"], 4.6),
    place("R02", "Mum's Kitchen", 15.4890, 73.8200, ["restaurant"], 4.4),
    place("R03", "Fisherman's Wharf", 15.4930, 73.8250, ["seafood_restaurant", "restaurant"], 4.5),
    place("R04", "Cafe Bodega", 15.4960, 73.8290, ["cafe"], 4.3),
    place("R05", "Sky Lounge Bar", 15.4950, 73.8260, ["bar", "restaurant"], 4.4),
    place("R06", "Ritz Classic", 15.5010, 73.8310, ["restaurant"], 4.1),
    place("R07", "Thalassa Fine Dining", 15.5440, 73.7660, ["fine_dining_restaurant", "restaurant"], 4.7),
    place("R08", "Pure Veg Bhojanalay", 15.4970, 73.8240, ["restaurant"], 4.0),
]


def seed(*, children=0, budget=25000, user=USER):
    """A 3-day Goa trip, 2 adults (+children). Day 1: museum 10:00, lunch 13:00, Fort Aguada 15:00 (the afternoon slot we
    swap), a booked sunset spot 17:30 (pinned), dinner 19:30. Day 2: two stops. Costs are the plan's real costs."""
    tid = f"trip_{uuid.uuid4().hex[:10]}"
    itin = f"it_{tid}"
    travelers = [{"id": "t1", "type": "ADULT"}, {"id": "t2", "type": "ADULT"}] + [{"id": f"c{i}", "type": "CHILD"} for i in range(children)]
    ids = {}
    with database.SessionLocal() as db:
        db.add(models_trip.TripModel(
            id=tid, user_id=user, title="Goa Trip", status="PLANNING", itinerary_status="READY",
            start_date=(TODAY + timedelta(days=1)).isoformat(), end_date=(TODAY + timedelta(days=3)).isoformat(), total_days=3,
            destination_json=json.dumps(DEST), travelers_json=json.dumps(travelers),
            preferences_snapshot_json=json.dumps({"travelStyles": ["CULTURE", "FOODIE"], "dietaryPreferences": ["MIXED"]}),
            budget_json=json.dumps({"level": "MODERATE", "targetAmount": budget, "currency": "INR"}),
            created_at="2026-11-01", updated_at="2026-11-01"))
        db.add(MI.ItineraryModel(id=itin, trip_id=tid, version=1, status="READY", provider_name="OPENAI", created_at="x", updated_at="x"))
        for n in (1, 2):
            db.add(MI.ItineraryDayModel(id=f"d{n}_{tid}", itinerary_id=itin, day_number=n,
                                        date=(TODAY + timedelta(days=n)).isoformat(), title=f"Day {n}"))
        spec = [
            ("museum", 1, "10:00 AM", "Panaji Heritage Walk", 300, "SIGHTSEEING", 15.4989, 73.8278, "gp_h1", {}),
            ("lunch", 1, "01:00 PM", "Lunch at Mum's Kitchen", 1400, "DINING", 15.4890, 73.8200, "gp_R02", {}),
            ("fort", 1, "03:00 PM", "Fort Aguada", 600, "SIGHTSEEING", 15.4920, 73.7731, "gp_P01", {}),
            ("sunset", 1, "06:30 PM", "Sunset Beach Club (booked)", 2500, "SIGHTSEEING", 15.4807, 73.8092, "gp_h3",
             {"is_confirmed": True}),
            ("dinner", 1, "07:30 PM", "Dinner at Casa Verde", 2200, "DINING", 15.4960, 73.8290, "gp_h4", {}),
            ("d2a", 2, "10:00 AM", "Basilica Visit", 400, "SIGHTSEEING", 15.5009, 73.9116, "gp_h5", {}),
            ("d2b", 2, "02:00 PM", "Spice Farm Lunch", 1200, "DINING", 15.4480, 74.0140, "gp_h6", {}),
        ]
        for name, day, slot_time, title, cost, typ, lat, lng, pid, extra in spec:
            ids[name] = f"{name}_{tid}"
            db.add(MI.ItineraryActivityModel(
                id=ids[name], day_id=f"d{day}_{tid}", time_slot=slot_time, title=title, description="d", activity_type=typ,
                location_name=title, latitude=lat, longitude=lng, estimated_cost_inr=cost, place_id=pid,
                verify_status="verified", hours_status="open", **extra))
        db.commit()
    return tid, itin, ids


def day_state(db, tid, day_no=1):
    rows = db.query(MI.ItineraryActivityModel).filter(MI.ItineraryActivityModel.day_id == f"d{day_no}_{tid}").all()
    return sorted((S._row_values(a) for a in rows), key=lambda r: r["id"])



def fp(db, tid):
    """Every column of every row of the whole itinerary, as one string (byte for byte)."""
    rows = []
    for n in (1, 2):
        rows += day_state(db, tid, n)
    return json.dumps(rows, sort_keys=True, default=str)


# ---- 1. remove, then undo = the identical plan
tid, itin, ids = seed()
redis = FakeRedis()
with database.SessionLocal() as db:
    before = fp(db, tid)
    other_day = day_state(db, tid, 2)
    t0 = S.alternatives(db, USER, itin, ids["fort"], pool=POOL)["totals"]
    out = S.remove(db, redis, USER, itin, ids["fort"])
    gone = db.query(MI.ItineraryActivityModel).filter_by(id=ids["fort"]).first()
    check("remove: the stop is deleted from its day", gone is None)
    check("remove: plan_diff names it and can_undo is true", out["plan_diff"]["removed"][0]["name"] == "Fort Aguada" and out["can_undo"])
    check("remove: the other day is untouched", day_state(db, tid, 2) == other_day)
    check("headroom grows by exactly the removed cost (Rs 600)", out["totals"]["left"] - t0["left"] == 600
          and out["totals"]["committed"] == t0["committed"] - 600, (t0, out["totals"]))
    un = S.undo(db, redis, USER, itin)
    check("undo restores the plan byte for byte", fp(db, tid) == before)
    check("undo gives the budget back (totals as before)", un["totals"] == t0, un["totals"])
    try:
        S.undo(db, redis, USER, itin)
        check("a second undo has nothing to undo", False)
    except S.SwapError as e:
        check("a second undo has nothing to undo (404)", e.status == 404)

# ---- 2. a day may have zero stops
tid2, itin2, ids2 = seed()
with database.SessionLocal() as db:
    before = fp(db, tid2)
    S.remove(db, redis, USER, itin2, ids2["d2a"])
    out = S.remove(db, redis, USER, itin2, ids2["d2b"])
    day2 = db.query(MI.ItineraryDayModel).filter_by(id=f"d2_{tid2}").first()
    n = db.query(MI.ItineraryActivityModel).filter_by(day_id=f"d2_{tid2}").count()
    check("the last stop removed: the day still exists, with 0 stops", day2 is not None and n == 0 and out["plan_diff"]["dayEmpty"])
    from trip_lifecycle import activities_by_day
    days = db.query(MI.ItineraryDayModel).filter_by(itinerary_id=itin2).order_by(MI.ItineraryDayModel.day_number).all()
    grouped = activities_by_day(db, [d.id for d in days])
    check("the itinerary still lists every day (the empty one with no stops)", [d.day_number for d in days] == [1, 2]
          and not grouped.get(f"d2_{tid2}") and len(grouped.get(f"d1_{tid2}", [])) == 5)
    import budget_rebalance as BR
    rows = BR.load_rows(db, S.resolve_trip(db, USER, itin2))
    check("loaders and totals work with an empty day", len(rows) == 5 and S.plan_totals(db, S.resolve_trip(db, USER, itin2), rows)["budget"] == 25000)
    check("day 1 can still be swapped next to an empty day", len(S.alternatives(db, USER, itin2, ids2["fort"], pool=POOL)["options"]) > 0)
    S.undo(db, redis, USER, itin2)
    S.undo(db, redis, USER, itin2)
    check("undoing both removals brings the day back exactly", fp(db, tid2) == before)

# ---- 3. pinned stops can't be removed
tid3, itin3, ids3 = seed()
with database.SessionLocal() as db:
    d = db.query(MI.ItineraryActivityModel).filter_by(id=ids3["museum"]).first()
    d.is_done = True
    t = db.query(MI.ItineraryActivityModel).filter_by(id=ids3["d2a"]).first()
    t.activity_type = "TRANSIT"
    db.commit()
    snap = fp(db, tid3)
    for what, key in (("booked (confirmed)", "sunset"), ("done", "museum"), ("transit", "d2a")):
        try:
            S.remove(db, redis, USER, itin3, ids3[key])
            check(f"a {what} stop can't be removed", False)
        except S.SwapError as e:
            check(f"a {what} stop can't be removed: 409 slot_pinned", e.status == 409 and e.code == "slot_pinned", e.code)
    check("the refused removals changed nothing", fp(db, tid3) == snap)
    trip = S.resolve_trip(db, USER, itin3)
    trip.preferences_snapshot = {**(trip.preferences_snapshot or {}), "planCard": {"id": "x"}}
    db.commit()
    try:
        S.remove(db, redis, USER, itin3, ids3["lunch"])
        check("a checked plan's stop can't be removed", False)
    except S.SwapError as e:
        check("a checked plan's stop can't be removed: 409", e.status == 409 and e.code == "slot_pinned", e.code)
    try:
        S.remove(db, redis, "someone_else", itin3, ids3["fort"])
        check("another user's stop can't be removed", False)
    except S.SwapError as e:
        check("another user's stop can't be removed (404)", e.status == 404)

# ---- 4. what pointed at the stop points at it again
tid4, itin4, ids4 = seed()
with database.SessionLocal() as db:
    db.execute(text("PRAGMA foreign_keys=ON"))     # this connection only: ON DELETE SET NULL really runs
    db.add(models_package.TripExpenseModel(id="exp_1", trip_id=tid4, activity_id=ids4["fort"], title="Tickets", amount=600,
                                           category="Activities", paid_by="Me", is_split=False, created_at="2026-12-01"))
    db.commit()
    S.remove(db, redis, USER, itin4, ids4["fort"])
    nulled = db.query(models_package.TripExpenseModel).filter_by(id="exp_1").first().activity_id is None
    S.undo(db, redis, USER, itin4)
    back = db.query(models_package.TripExpenseModel).filter_by(id="exp_1").first().activity_id
    db.execute(text("PRAGMA foreign_keys=OFF"))
    check("an expense linked to the stop is un-linked by the delete, and re-linked by Undo", nulled and back == ids4["fort"], (nulled, back))

# ---- 5. re-timing: removing a stop re-checks the later ones from the stop before it (never earlier, never dropped)
tid5, itin5, ids5 = seed()
with database.SessionLocal() as db:
    out = S.remove(db, redis, USER, itin5, ids5["lunch"])      # Panaji 10:00 -> (lunch gone) -> Fort 15:00 -> booked 18:30
    times = {r["id"]: r["time_slot"] for r in day_state(db, tid5)}
    check("re-time: later stops never move earlier", times[ids5["fort"]] == "03:00 PM" and times[ids5["dinner"]] == "07:30 PM", times)
    check("re-time: nothing was dropped (4 stops left)", len(times) == 4)

# ---- 6. REGRESSION: swap on a day that had a stop removed, then unwind both
tid6, itin6, ids6 = seed()
with database.SessionLocal() as db:
    before = fp(db, tid6)
    S.remove(db, redis, USER, itin6, ids6["lunch"])
    res = S.alternatives(db, USER, itin6, ids6["fort"], pool=POOL)
    check("swap options still load on a day that had a stop removed", len(res["options"]) > 0)
    sw = S.swap(db, redis, USER, itin6, ids6["fort"], res["options"][0]["id"], pool=POOL)
    check("a swap still works there", sw["plan_diff"]["changed"] and sw["totals"]["committed"] <= sw["totals"]["budget"])
    S.undo(db, redis, USER, itin6)      # the swap
    S.undo(db, redis, USER, itin6)      # the removal
    check("undo unwinds the swap then the removal: the original plan, byte for byte", fp(db, tid6) == before)

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
