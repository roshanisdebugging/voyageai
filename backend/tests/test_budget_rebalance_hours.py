"""
Budget AI with opening hours on (PLAN.md "Trip AI: open places first", T4): a replacement must be a pool place that is
open at that activity's date and time and not already in the trip; it takes Google's place_id and coordinates (no other
look-up). Google unreachable: no replacement, removals still close the gap, and a note says why.
Agra trip Thu / Fri (Taj Mahal closed) / Sat. SQLite, fake Redis, fake model, fake Google. No network.
Run from backend/: python -m tests.test_budget_rebalance_hours
"""
import json
import os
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

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'rebalance_hours.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import models_db  # noqa: E402,F401
import models_itinerary as MI  # noqa: E402
import models_place  # noqa: E402,F401
import models_package  # noqa: E402,F401
import models_trip  # noqa: E402
import budget_rebalance as BR  # noqa: E402
import ai_provider  # noqa: E402
from tests import open_places_fixtures as FX  # noqa: E402

database.Base.metadata.create_all(bind=database.engine)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" and not cond else ""), flush=True)


class FakeRedis:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def setex(self, k, ttl, v):
        self.d[k] = v

    def delete(self, k):
        return 1 if self.d.pop(k, None) is not None else 0


class FakeAI:
    def __init__(self, candidates):
        self.candidates, self.contexts = candidates, []

    def generate_budget_rebalance(self, context):
        self.contexts.append(context)
        return {"candidates": self.candidates}


GOOGLE_LOOKUPS = []


def search(query):                     # the old per-candidate Google check: must not run when hours are on
    GOOGLE_LOOKUPS.append(query)
    raise AssertionError("no per-candidate look-up with a pool")


USER = f"usr_rbh_{uuid.uuid4().hex[:8]}"
START = FX.thursday_start()


def seed():
    """Thu: Agra Fort (pid_fort, 1000). Fri: Heritage Tour 10 AM (4000), Rooftop Dinner 8 PM (3000).
    Sat: Sunset Cruise 6 PM (1500). Planned 9500."""
    tid = f"trip_{uuid.uuid4().hex[:10]}"
    itin = f"it_{tid}"
    ids = {}
    with database.SessionLocal() as db:
        db.add(models_trip.TripModel(
            id=tid, user_id=USER, title="Agra Trip", status="PLANNING", itinerary_status="READY",
            start_date=START.isoformat(), end_date=(START + timedelta(days=2)).isoformat(), total_days=3,
            destination_json=json.dumps(FX.AGRA), travelers_json=json.dumps([{"id": "t1", "type": "ADULT"}, {"id": "t2", "type": "ADULT"}]),
            preferences_snapshot_json=json.dumps({"travelStyles": ["CULTURE"]}),
            budget_json=json.dumps({"level": "MODERATE", "targetAmount": 9500, "currency": "INR"}),
            created_at="2026-11-01", updated_at="2026-11-01"))
        db.add(MI.ItineraryModel(id=itin, trip_id=tid, version=1, status="READY", provider_name="OPENAI", created_at="x", updated_at="x"))
        for n in range(1, 4):
            db.add(MI.ItineraryDayModel(id=f"d{n}_{tid}", itinerary_id=itin, day_number=n,
                                        date=(START + timedelta(days=n - 1)).isoformat(), title=f"Day {n}"))
        spec = [  # key, day, slot, title, cost, type, place_id
            ("fort", 1, "10:00 AM", "Agra Fort", 1000, "SIGHTSEEING", "pid_fort_00000"),
            ("tour", 2, "10:00 AM", "Private Heritage Tour", 4000, "SIGHTSEEING", None),
            ("dinner", 2, "08:00 PM", "Rooftop Dinner", 3000, "DINING", None),
            ("cruise", 3, "06:00 PM", "Sunset Cruise", 1500, "SIGHTSEEING", None),
        ]
        for key, day, slot, title, cost, typ, pid in spec:
            ids[key] = f"{key}_{tid}"
            db.add(MI.ItineraryActivityModel(id=ids[key], day_id=f"d{day}_{tid}", time_slot=slot, title=title,
                                             description=f"About {title}", activity_type=typ, location_name=title,
                                             latitude=27.17, longitude=78.01, estimated_cost_inr=cost, place_id=pid))
        db.commit()
    return tid, ids


def rep(name, cost, ref=None):
    r = {"name": name, "description": f"About {name}", "locationName": name, "latitude": 1.0, "longitude": 1.0,
         "estimatedCost": cost}
    if ref:
        r["placeRef"] = ref
    return r


def candidates(ids):
    return [
        {"activityId": ids["tour"], "kind": "REPLACE", "replacement": rep("Taj Mahal", 200, FX.ref("pid_taj_000000"))},     # closed Fridays
        {"activityId": ids["tour"], "kind": "REPLACE", "replacement": rep("Fake Fort", 100, "Pzzzzzzz")},                   # not a pool place
        {"activityId": ids["tour"], "kind": "REPLACE", "replacement": rep("Agra Fort", 100, FX.ref("pid_fort_00000"))},     # already in the trip
        {"activityId": ids["tour"], "kind": "REPLACE", "replacement": rep("Itimad-ud-Daulah", 300, FX.ref("pid_itimad_000"))},
        {"activityId": ids["cruise"], "kind": "REPLACE", "replacement": rep("Mehtab Bagh", 100, FX.ref("pid_mehtab_000"))},  # closes 17:00, slot 18:00
        {"activityId": ids["dinner"], "kind": "REPLACE", "replacement": rep("Pinch of Spice", 800)},                         # no ref: matched by name
    ]


# ---------------------------------------------------------------- hours on, Google reachable
search_calls = FX.install()
tid, ids = seed()
ai = FakeAI(candidates(ids))
p = BR.propose_changes(database.SessionLocal(), tid, 7000, ai=ai, search_fn=search)
ch = {c["activityId"]: c for c in p["changes"]}
ctx = {a["id"]: a for a in ai.contexts[0]["activities"]}
opts = lambda key: [o["name"] for o in ctx[ids[key]]["options"]]

check("the model's context says hours are checked", ai.contexts[0].get("hoursChecked") is True)
check("Friday 10 AM options: open sights only, Taj (closed Fri) and Agra Fort (in the trip) left out",
      set(opts("tour")) == {"Itimad-ud-Daulah", "Mehtab Bagh", "Akbar's Tomb"}, opts("tour"))
check("options are best rated first", opts("tour")[0] in ("Itimad-ud-Daulah", "Akbar's Tomb"), opts("tour"))
check("Saturday 6 PM sight: nothing open, no options", opts("cruise") == [], opts("cruise"))
check("8 PM dinner: open restaurants only", set(opts("dinner")) == {"Pinch of Spice", "Peshawri"}, opts("dinner"))

tour = ch.get(ids["tour"])
check("closed / unknown / already-in-trip refs dropped; the open one kept",
      tour is not None and tour["kind"] == "REPLACE" and tour["after"]["title"] == "Itimad-ud-Daulah", tour and tour["after"])
check("... with Google's place_id and coordinates, verified and open",
      tour and tour["after"]["placeId"] == "pid_itimad_000" and tour["after"]["latitude"] == 27.1929
      and tour["after"]["verifyStatus"] == "verified" and tour["after"]["hoursStatus"] == "open", tour and tour["after"])
check("a place closed at the slot is dropped (Mehtab Bagh at 6 PM)",
      not (ids["cruise"] in ch and ch[ids["cruise"]]["kind"] == "REPLACE"), ch.get(ids["cruise"]))
din = ch.get(ids["dinner"])
check("a replacement with no ref is matched by name in the pool",
      din is not None and din["after"] and din["after"]["placeId"] == "pid_pinch_0000" and din["after"]["hoursStatus"] == "open", din)
check("no per-candidate Google look-up when the pool is used", GOOGLE_LOOKUPS == [], GOOGLE_LOOKUPS)
check("the cut reaches the budget", p["reachesTarget"] and p["plannedAfter"] <= 7000, p["plannedAfter"])
check("no 'opening hours' note when Google is reachable", not any("opening hours" in n for n in p["notes"]), p["notes"])

# apply saves hoursStatus and the Google place
R = FakeRedis()
with database.SessionLocal() as db:
    prop = BR.propose(db, R, USER, tid, 7000, ai=FakeAI(candidates(ids)), search_fn=search)
    chosen = [c["id"] for c in prop["changes"] if c["activityId"] == ids["tour"]]
    BR.apply(db, R, USER, tid, prop["proposalId"], chosen)
with database.SessionLocal() as db:
    a = db.query(MI.ItineraryActivityModel).filter_by(id=ids["tour"]).first()
    check("apply: the activity now is the open place, hours_status 'open'",
          a.title == "Itimad-ud-Daulah" and a.place_id == "pid_itimad_000" and a.hours_status == "open"
          and a.time_slot == "10:00 AM", (a.title, a.place_id, a.hours_status, a.time_slot))

# ---------------------------------------------------------------- Google unreachable: removals only
search_calls = FX.install()
search_calls.down = True
tid2, ids2 = seed()
p2 = BR.propose_changes(database.SessionLocal(), tid2, 7000, ai=FakeAI(candidates(ids2)), search_fn=search)
check("unreachable: no replacement is offered", all(c["kind"] == "REMOVE" for c in p2["changes"]), [c["kind"] for c in p2["changes"]])
check("... removals still close the gap", p2["reachesTarget"] and p2["plannedAfter"] <= 7000, p2["plannedAfter"])
check("... with the note", any("Can't check opening hours" in n for n in p2["notes"]), p2["notes"])

# ---------------------------------------------------------------- the real mock provider picks from the options
FX.install()
tid3, ids3 = seed()
p3 = BR.propose_changes(database.SessionLocal(), tid3, 7000, ai=ai_provider.MockAIProvider())
reps = [c for c in p3["changes"] if c["kind"] == "REPLACE"]
check("mock provider: every replacement is an open pool place",
      reps and all(c["after"]["hoursStatus"] == "open" and c["after"]["placeId"] for c in reps), [c["after"] for c in reps])

print(f"\n{sum(results)}/{len(results)} passed", flush=True)
sys.exit(0 if all(results) else 1)
