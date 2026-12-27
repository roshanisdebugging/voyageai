"""
Budget AI engine (budget_rebalance.py): fit a generated trip to a new budget, lower or higher.
App DB = throwaway SQLite, Redis = an in-memory fake, the model and Google = fakes. No network.
Checks: classify (cut / upgrade by any amount / fits / all locked), the lock rules (done, booked, transit, past day, free,
checked plan, focused-trip placeholders), validation (costs come from the database, wrong direction, duplicates, out of
area, Google no-match dropped / unavailable kept unchecked, Google's place_id and coordinates used), the greedy pick (cut
closes the gap with no extra change, upgrade never goes over the budget, unreachable target), no limit on the number of
changes (when the model's ideas fall short the server removes stops / turns swaps into removals until it fits), no model call when the plan
fits, a failing model changes nothing, apply (only the chosen changes, budget saved, budget-only, stale, expired, used
once, a failing save keeps the preview), undo (rows with the same ids, the budget, refused after a later edit, used once)
and status.
Run from backend/: python -m tests.test_budget_rebalance
"""
import json
import os
import sys
import tempfile
import uuid
from datetime import timedelta
from pathlib import Path
from unittest import mock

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

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'rebalance.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import models_db  # noqa: E402,F401
import models_itinerary as MI  # noqa: E402
import models_place  # noqa: E402,F401
import models_package  # noqa: E402,F401  (travel there and back is part of the plan cost)
import models_trip  # noqa: E402
import budget_rebalance as BR  # noqa: E402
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

    def delete(self, k):
        return 1 if self.d.pop(k, None) is not None else 0


class FakeAI:
    def __init__(self, candidates=None, fail=False):
        self.candidates, self.fail, self.calls, self.contexts = candidates or [], fail, 0, []

    def generate_budget_rebalance(self, context):
        self.calls += 1
        self.contexts.append(context)
        if self.fail:
            raise RuntimeError("boom")
        return {"candidates": self.candidates}


class Found:
    def __init__(self, results=(), unavailable=False):
        self.results, self.unavailable, self.ambiguous = list(results), unavailable, False


PLACES = {
    "nahargarh fort": {"name": "Nahargarh Fort", "latitude": 26.9373, "longitude": 75.8153, "place_id": "pid_nahargarh"},
    "rawat misthan kachori": {"name": "Rawat Misthan Kachori", "latitude": 26.90, "longitude": 75.78, "place_id": "pid_rawat"},
    "albert hall museum": {"name": "Albert Hall Museum", "latitude": 26.9117, "longitude": 75.8195, "place_id": "pid_albert"},
    "qutub minar": {"name": "Qutub Minar", "latitude": 28.5245, "longitude": 77.1855, "place_id": "pid_qutub"},   # Delhi: far outside the trip area
    "jaipur wax museum": {"name": "Jaipur Wax Museum", "latitude": 26.9855, "longitude": 75.8513, "place_id": "pid_wax"},
}
GOOGLE = {"down": False, "queries": []}


def search(query):
    GOOGLE["queries"].append(query)
    if GOOGLE["down"]:
        return Found(unavailable=True)
    q = query.lower()
    for key, place in PLACES.items():
        if q.startswith(key):
            return Found([place])
    return Found([])


TODAY = today_ist()
USER, OTHER = f"usr_rb_{uuid.uuid4().hex[:8]}", f"usr_rb_o_{uuid.uuid4().hex[:8]}"
DEST = {"name": "Jaipur", "latitude": 26.91, "longitude": 75.79}


def seed(user=USER, budget=6000, all_locked=False, plan_card=False, purpose=None):
    """3 days from tomorrow + one past day. Planned = 8900; the changeable ones for a cut: amber 2000, lunch 800,
    palace 1500, dinner 1800 (6100). Locked: transfer (transit), jantar (done), walk (free, cut only), hawa (confirmed),
    old (past day)."""
    tid = f"trip_{uuid.uuid4().hex[:10]}"
    itin = f"it_{tid}"
    prefs = {"travelStyles": ["CULTURE"]}
    if plan_card:
        prefs["planCard"] = {"id": "x"}
    ids = {}
    with database.SessionLocal() as db:
        db.add(models_trip.TripModel(
            id=tid, user_id=user, title="Jaipur Trip", status="PLANNING", itinerary_status="READY",
            start_date=(TODAY + timedelta(days=1)).isoformat(), end_date=(TODAY + timedelta(days=3)).isoformat(), total_days=3,
            destination_json=json.dumps(DEST), travelers_json=json.dumps([{"id": "t1", "type": "ADULT"}, {"id": "t2", "type": "ADULT"}]),
            preferences_snapshot_json=json.dumps(prefs), budget_json=json.dumps({"level": "MODERATE", "targetAmount": budget, "currency": "INR"}),
            purpose_type=purpose, created_at="2026-11-01", updated_at="2026-11-01"))
        db.add(MI.ItineraryModel(id=itin, trip_id=tid, version=1, status="READY", provider_name="OPENAI", created_at="x", updated_at="x"))
        days = {0: TODAY - timedelta(days=1), 1: TODAY + timedelta(days=1), 2: TODAY + timedelta(days=2), 3: TODAY + timedelta(days=3)}
        for n, d in days.items():
            db.add(MI.ItineraryDayModel(id=f"d{n}_{tid}", itinerary_id=itin, day_number=n, date=d.isoformat(), title=f"Day {n}"))
        spec = [  # name, day, title, cost, type, extra
            ("old", 0, "Old Market Walk", 600, "SIGHTSEEING", {}),
            ("amber", 1, "Amber Fort", 2000, "SIGHTSEEING", {}),
            ("lunch", 1, "Lunch at LMB", 800, "DINING", {}),
            ("transfer", 1, "Airport Transfer", 500, "TRANSIT", {}),
            ("palace", 2, "City Palace", 1500, "SIGHTSEEING", {}),
            ("jantar", 2, "Jantar Mantar", 1000, "SIGHTSEEING", {"is_done": True}),
            ("walk", 2, "Free Walk", 0, "SIGHTSEEING", {}),
            ("hawa", 3, "Hawa Mahal", 700, "SIGHTSEEING", {"is_confirmed": True}),
            ("dinner", 3, "Chokhi Dhani Dinner", 1800, "DINING", {}),
        ]
        for name, day, title, cost, typ, extra in spec:
            ids[name] = f"{name}_{tid}"
            if all_locked:
                extra = {**extra, "is_done": True}
            db.add(MI.ItineraryActivityModel(id=ids[name], day_id=f"d{day}_{tid}", time_slot="10:00 AM", title=title,
                                             description=f"About {title}", activity_type=typ, location_name=title,
                                             latitude=26.92, longitude=75.80, estimated_cost_inr=cost, **extra))
        db.commit()
    return tid, ids


def db_act(aid):
    with database.SessionLocal() as db:
        a = db.query(MI.ItineraryActivityModel).filter(MI.ItineraryActivityModel.id == aid).first()
        return None if a is None else {c.name: getattr(a, c.name) for c in MI.ItineraryActivityModel.__table__.columns}


def db_budget(tid):
    with database.SessionLocal() as db:
        return dict(db.query(models_trip.TripModel).filter(models_trip.TripModel.id == tid).first().budget or {})


def rep(name, cost, lat=1.0, lng=1.0):
    return {"name": name, "description": f"About {name}", "locationName": name, "latitude": lat, "longitude": lng, "estimatedCost": cost}


def cut_candidates(ids):
    return [
        {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500), "reason": "cheaper"},
        {"activityId": ids["dinner"], "kind": "REPLACE", "replacement": rep("Rawat Misthan Kachori", 300), "reason": "cheaper"},
        {"activityId": ids["lunch"], "kind": "REMOVE", "reason": "skip"},
        {"activityId": ids["jantar"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 100)},         # done: locked
        {"activityId": ids["hawa"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 100)},          # confirmed: locked
        {"activityId": ids["transfer"], "kind": "REMOVE"},                                                      # transit: locked
        {"activityId": ids["walk"], "kind": "REMOVE"},                                                          # free: nothing to save
        {"activityId": ids["old"], "kind": "REMOVE"},                                                           # past day: locked
        {"activityId": "no_such_activity", "kind": "REMOVE"},
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 2000)},       # dearer: wrong way for a cut
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Amber Fort", 100)},                # already in the trip
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Qutub Minar", 100)},               # Google finds it, but it is in Delhi
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Totally Unknown Place", 100)},     # Google does not know it
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": {"name": "", "estimatedCost": 100}},    # no name
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", float("nan"))},
        {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 400), "reason": "museum"},
    ]


# ---------------------------------------------------------------- classify
check("planned > budget is a cut", BR.classify(8900, 6000) == "CUT")
check("planned < budget by 1 rupee is an upgrade (no threshold)", BR.classify(8900, 8901) == "UPGRADE")
check("planned == budget fits", BR.classify(8900, 8900) == "FITS")
check("nothing changeable fits whatever the amounts", BR.classify(8900, 100, changeable=0) == "FITS")
check("a raised budget that is still under the plan is still a cut", BR.classify(30000, 25000) == "CUT")

# ---------------------------------------------------------------- lock rules and planned cost
tid, ids = seed()
with database.SessionLocal() as db:
    trip = db.query(models_trip.TripModel).filter(models_trip.TripModel.id == tid).first()
    rows = {r.id: r for r in BR.load_rows(db, trip)}
check("planned = the sum of the known costs (what the budget strip shows)", BR.planned_cost(rows.values()) == 8900, BR.planned_cost(rows.values()))
why = {n: BR.lock_reason(rows[i], "CUT", False) for n, i in ids.items()}
check("done / booked / transit / past day / free are locked for a cut",
      why["jantar"] == "done" and why["hawa"] == "booked" and why["transfer"] == "transit" and why["old"] == "past_day" and why["walk"] == "free", why)
check("paid, normal activities can change", all(why[n] is None for n in ("amber", "lunch", "palace", "dinner")), why)
check("a free activity can be upgraded on a normal trip", BR.lock_reason(rows[ids["walk"]], "UPGRADE", False) is None)
check("a free activity is a placeholder on a work / event trip (not upgraded)", BR.lock_reason(rows[ids["walk"]], "UPGRADE", True) == "placeholder")

# ---------------------------------------------------------------- cut
ai = FakeAI(cut_candidates(ids))
p = BR.propose_changes(database.SessionLocal(), tid, 6000, ai=ai, search_fn=search)
ch = {c["activityId"]: c for c in p["changes"]}
check("cut: direction, planned before, gap", p["direction"] == "CUT" and p["plannedBefore"] == 8900 and p["currentBudget"] == 6000, (p["direction"], p["plannedBefore"]))
check("cut: the model saw only changeable activities (no locked one)",
      {a["id"] for a in ai.contexts[0]["activities"]} == {ids[n] for n in ("amber", "lunch", "palace", "dinner")},
      [a["id"] for a in ai.contexts[0]["activities"]])
check("cut: locked, free, unknown, wrong-way, duplicate, outside-area and no-match candidates are dropped",
      set(ch) == {ids["amber"], ids["dinner"], ids["lunch"], ids["palace"]}, sorted(ch))
check("cut: the saving is computed from the saved cost, not the model", ch[ids["amber"]]["delta"] == -1500 and ch[ids["amber"]]["before"]["cost"] == 2000)
check("cut: the Google place_id and coordinates replace the model's", ch[ids["amber"]]["after"]["placeId"] == "pid_nahargarh"
      and ch[ids["amber"]]["after"]["latitude"] == 26.9373 and ch[ids["amber"]]["after"]["verifyStatus"] == "verified", ch[ids["amber"]]["after"])
check("cut: a removal saves its whole cost", ch[ids["lunch"]]["kind"] == "REMOVE" and ch[ids["lunch"]]["delta"] == -800 and ch[ids["lunch"]]["after"] is None)
rec = {c["activityId"] for c in p["changes"] if c["recommended"]}
check("cut: picks only what closes the gap (2900) and no more", rec == {ids["amber"], ids["dinner"]} and p["plannedAfter"] == 5900 and p["reachesTarget"] and p["shortfall"] == 0, (sorted(rec), p["plannedAfter"]))
check("cut: the unpicked valid changes are still listed as alternatives", not ch[ids["palace"]]["recommended"] and not ch[ids["lunch"]]["recommended"])

p2 = BR.propose_changes(database.SessionLocal(), tid, 1000, ai=FakeAI(cut_candidates(ids)), search_fn=search)
check("cut: a target that can't be reached removes everything that may change; only the locked cost (2800) is left",
      not p2["reachesTarget"] and p2["plannedAfter"] == 2800 and p2["shortfall"] == 1800
      and all(c["recommended"] and c["kind"] == "REMOVE" for c in p2["changes"]) and len(p2["changes"]) == 4
      and any("done, booked or fixed" in n for n in p2["notes"]), (p2["plannedAfter"], p2["notes"]))

# ---------------------------------------------------------------- no limit: the server closes the gap itself
# The model suggests one swap for a ₹5,400 gap: the server removes the priciest stops it left alone, until it fits.
p9 = BR.propose_changes(database.SessionLocal(), tid, 3500, ai=FakeAI([
    {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500)}]), search_fn=search)
ch9 = {c["activityId"]: c for c in p9["changes"]}
check("too few ideas: the swap is kept, the priciest other stops are removed, and the plan fits",
      p9["reachesTarget"] and p9["plannedAfter"] == 3300 and ch9[ids["amber"]]["kind"] == "REPLACE"
      and all(ch9[ids[n]]["kind"] == "REMOVE" and ch9[ids[n]]["reason"] == BR.FIT_REASON and ch9[ids[n]]["delta"] == -ch9[ids[n]]["before"]["cost"]
              for n in ("dinner", "palace", "lunch"))
      and all(c["recommended"] for c in p9["changes"]), (p9["plannedAfter"], sorted((c["kind"], c["before"]["title"]) for c in p9["changes"])))
check("too few ideas: locked stops are never added, ids stay unique",
      not set(ch9) & {ids[n] for n in ("jantar", "hawa", "transfer", "walk", "old")}
      and sorted(c["id"] for c in p9["changes"]) == sorted(f"c{n}" for n in range(1, len(p9["changes"]) + 1)), sorted(ch9))

# Every stop already has a swap, but swaps alone can't reach ₹3,000: the dearest swaps become removals, only as needed.
p10 = BR.propose_changes(database.SessionLocal(), tid, 3000, ai=FakeAI([
    {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500)},
    {"activityId": ids["dinner"], "kind": "REPLACE", "replacement": rep("Rawat Misthan Kachori", 300)},
    {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 400)},
    {"activityId": ids["lunch"], "kind": "REPLACE", "replacement": rep("Jaipur Wax Museum", 200)}]), search_fn=search)
ch10 = {c["activityId"]: c for c in p10["changes"]}
check("swaps not enough: the dearest swaps turn into removals until it fits, the cheapest swap stays",
      p10["reachesTarget"] and p10["plannedAfter"] == 3000 and ch10[ids["lunch"]]["kind"] == "REPLACE"
      and all(ch10[ids[n]]["kind"] == "REMOVE" and ch10[ids[n]]["reason"] == BR.FIT_SWAP_REASON and ch10[ids[n]]["after"] is None
              for n in ("amber", "palace", "dinner")), (p10["plannedAfter"], {c["before"]["title"]: c["kind"] for c in p10["changes"]}))

# The server-added removals apply (and undo) like any other change.
R6 = FakeRedis()
tid_g, ids_g = seed(budget=20000)
with database.SessionLocal() as db:
    pg = BR.propose(db, R6, USER, tid_g, 3500, ai=FakeAI([
        {"activityId": ids_g["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500)}]), search_fn=search)
    rg = BR.apply(db, R6, USER, tid_g, pg["proposalId"], [c["id"] for c in pg.get("changes") or [] if c.get("recommended")])
check("server-added removals apply: the plan ends within the budget",
      rg["applied"] == 4 and rg["plannedAfter"] == 3300 and db_act(ids_g["dinner"]) is None and db_act(ids_g["palace"]) is None
      and db_act(ids_g["amber"])["title"] == "Nahargarh Fort", rg)
with database.SessionLocal() as db:
    BR.undo(db, R6, USER, tid_g)
check("...and undo brings them back", db_act(ids_g["dinner"]) is not None and db_act(ids_g["amber"])["title"] == "Amber Fort")

# A big plan (₹49,700 for a ₹10,000 budget) with many stops: no cap on the number of changes.
tid_big, ids_big = seed(budget=10000)
with database.SessionLocal() as db:
    for n, (title, day, cost) in enumerate([("Hot Air Balloon", 1, 9000), ("Spa Day", 2, 7000), ("Panna Meena Stepwell", 3, 7000),
                                            ("Camel Safari", 1, 4000), ("Sound and Light Show", 3, 3500),
                                            ("Rambagh Palace Lunch", 2, 4200), ("Anokhi Museum", 3, 2700), ("Bapu Bazaar", 1, 800),
                                            ("Bar Palladio", 2, 2600)]):
        db.add(MI.ItineraryActivityModel(id=f"big{n}_{tid_big}", day_id=f"d{day}_{tid_big}", time_slot="05:00 PM", title=title,
                                         activity_type="SIGHTSEEING", location_name=title, latitude=26.92, longitude=75.80,
                                         estimated_cost_inr=cost))
    db.commit()
import ai_provider  # noqa: E402

p11 = BR.propose_changes(database.SessionLocal(), tid_big, 10000, ai=ai_provider.MockAIProvider())
rec11 = [c for c in p11["changes"] if c["recommended"]]
check("big plan, mock model: ₹49,700 -> within ₹10,000, with more than 12 candidates and more than 5 picked",
      p11["plannedBefore"] == 49700 and p11["reachesTarget"] and p11["plannedAfter"] <= 10000 and len(p11["changes"]) > 12 and len(rec11) > 5,
      (p11["plannedAfter"], len(p11["changes"]), len(rec11)))

# ---------------------------------------------------------------- Google unavailable keeps the candidate, unchecked
GOOGLE["down"] = True
p3 = BR.propose_changes(database.SessionLocal(), tid, 6000, ai=FakeAI([
    {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500, 26.94, 75.81)}]), search_fn=search)
GOOGLE["down"] = False
swaps3 = [c for c in p3["changes"] if c["kind"] == "REPLACE"]
a3 = swaps3[0]["after"] if swaps3 else {}
check("Google down: the candidate is kept, marked unchecked, with the model's coordinates",
      len(swaps3) == 1 and swaps3[0]["activityId"] == ids["amber"] and a3.get("verifyStatus") is None and a3.get("placeId") is None and a3.get("latitude") == 26.94
      and any("couldn't be checked" in n for n in p3["notes"]), (p3["changes"], p3["notes"]))
p3b = BR.propose_changes(database.SessionLocal(), tid, 6000, ai=FakeAI([
    {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 500, 28.5, 77.2)}]), search_fn=lambda q: Found(unavailable=True))
check("Google down: the model's own coordinates are still checked against the trip area (no swap; only removals)",
      not any(c["kind"] == "REPLACE" for c in p3b["changes"]), p3b["changes"])

# ---------------------------------------------------------------- upgrade
up_candidates = [
    {"activityId": ids["amber"], "kind": "REPLACE", "replacement": rep("Nahargarh Fort", 3000)},      # +1000
    {"activityId": ids["lunch"], "kind": "REPLACE", "replacement": rep("Rawat Misthan Kachori", 1500)},  # +700
    {"activityId": ids["palace"], "kind": "REPLACE", "replacement": rep("Albert Hall Museum", 1000)},     # cheaper: wrong way
    {"activityId": ids["walk"], "kind": "REPLACE", "replacement": rep("Jaipur Wax Museum", 300)},         # +300 (free stop upgraded)
    {"activityId": ids["dinner"], "kind": "REMOVE"},                                                      # removal is cut-only
]
p4 = BR.propose_changes(database.SessionLocal(), tid, 10000, ai=FakeAI(up_candidates), search_fn=search)
rec4 = [c for c in p4["changes"] if c["recommended"]]
check("upgrade: direction and headroom", p4["direction"] == "UPGRADE" and p4["plannedBefore"] == 8900)
check("upgrade: wrong-way and removal candidates are dropped", {c["activityId"] for c in p4["changes"]} == {ids["amber"], ids["lunch"], ids["walk"]},
      [c["activityId"] for c in p4["changes"]])
check("upgrade: picks in the model's order while the total stays within the budget (headroom 1100)",
      [c["activityId"] for c in rec4] == [ids["amber"]] and p4["plannedAfter"] == 9900 <= 10000, (rec4, p4["plannedAfter"]))
p5 = BR.propose_changes(database.SessionLocal(), tid, 8901, ai=FakeAI(up_candidates), search_fn=search)
check("upgrade: ₹1 of headroom is still an upgrade request; nothing fits, so nothing is picked and it says so",
      p5["direction"] == "UPGRADE" and not any(c["recommended"] for c in p5["changes"]) and p5["plannedAfter"] == 8900
      and any("No upgrade fits" in n for n in p5["notes"]), (p5["notes"]))

# ---------------------------------------------------------------- fits, locked, model failure
ai0 = FakeAI(cut_candidates(ids))
p6 = BR.propose_changes(database.SessionLocal(), tid, 8900, ai=ai0, search_fn=search)
check("fits: no model call, no changes", p6["direction"] == "FITS" and ai0.calls == 0 and p6["changes"] == [] and p6["reachesTarget"])
tid_l, _ = seed(all_locked=True)
ai1 = FakeAI([])
p7 = BR.propose_changes(database.SessionLocal(), tid_l, 100000, ai=ai1, search_fn=search)
check("everything locked: fits, no model call, and it says why", p7["direction"] == "FITS" and ai1.calls == 0 and any("can be changed" in n or "can't be" in n or "Nothing" in n for n in p7["notes"]), p7["notes"])
tid_c, _ = seed(plan_card=True)
ai2 = FakeAI([])
p8 = BR.propose_changes(database.SessionLocal(), tid_c, 3000, ai=ai2, search_fn=search)
check("a trip made from a checked plan is never changed", p8["direction"] == "FITS" and ai2.calls == 0 and p8["changes"] == [])
try:
    BR.propose_changes(database.SessionLocal(), tid, 6000, ai=FakeAI(fail=True), search_fn=search)
    check("model failure raises a friendly error", False)
except BR.RebalanceUnavailable as e:
    check("model failure raises a friendly error, nothing written", "try again" in str(e) and db_budget(tid)["targetAmount"] == 6000 and db_act(ids["amber"])["title"] == "Amber Fort", str(e))
for bad in (500, 20_000_000, "abc", None):
    try:
        BR.propose_changes(database.SessionLocal(), tid, bad, ai=FakeAI([]), search_fn=search)
        check(f"budget {bad!r} is refused", False)
    except ValueError:
        check(f"budget {bad!r} is refused", True)

# ---------------------------------------------------------------- propose + apply
R = FakeRedis()
tid_a, ids_a = seed(budget=20000)
with database.SessionLocal() as db:
    prop = BR.propose(db, R, USER, tid_a, 6000, ai=FakeAI(cut_candidates(ids_a)), search_fn=search)
check("propose: a preview id is returned and stored", bool(prop["proposalId"]) and any(k.startswith("budget_rebalance:proposal:") for k in R.d))
check("propose: nothing is saved yet", db_budget(tid_a)["targetAmount"] == 20000 and db_act(ids_a["amber"])["title"] == "Amber Fort")
by_act = {c["activityId"]: c["id"] for c in prop["changes"]}
chosen = [by_act[ids_a["amber"]], by_act[ids_a["lunch"]]]
with database.SessionLocal() as db:
    res = BR.apply(db, R, USER, tid_a, prop["proposalId"], chosen)
amber, lunch, dinner = db_act(ids_a["amber"]), db_act(ids_a["lunch"]), db_act(ids_a["dinner"])
check("apply: the chosen replacement is saved with Google's place", amber["title"] == "Nahargarh Fort" and amber["estimated_cost_inr"] == 500
      and amber["place_id"] == "pid_nahargarh" and amber["verify_status"] == "verified" and amber["latitude"] == 26.9373 and amber["time_slot"] == "10:00 AM", amber)
check("apply: the chosen removal is gone", lunch is None)
check("apply: a change that was not chosen is untouched", dinner["title"] == "Chokhi Dhani Dinner" and dinner["estimated_cost_inr"] == 1800)
b = db_budget(tid_a)
check("apply: the budget amount is saved and its level follows", b["targetAmount"] == 6000 and b["level"] in ("BUDGET", "MODERATE", "LUXURY") and b["currency"] == "INR", b)
check("apply: the result says what happened", res["applied"] == 2 and bool(res["undoId"]) and res["plannedAfter"] == 8900 - 1500 - 800, res)
with database.SessionLocal() as db:
    try:
        BR.apply(db, R, USER, tid_a, prop["proposalId"], chosen)
        check("apply: a preview is used once", False)
    except BR.ProposalExpired:
        check("apply: a preview is used once", True)

# budget only
R2 = FakeRedis()
tid_b, ids_b = seed(budget=20000)
with database.SessionLocal() as db:
    prop_b = BR.propose(db, R2, USER, tid_b, 12000, ai=FakeAI(cut_candidates(ids_b)), search_fn=search)
    res_b = BR.apply(db, R2, USER, tid_b, prop_b["proposalId"], [])
check("apply: nothing chosen saves the budget only", res_b["applied"] == 0 and db_budget(tid_b)["targetAmount"] == 12000 and db_act(ids_b["amber"])["title"] == "Amber Fort")
with database.SessionLocal() as db:
    res_c = BR.apply(db, None, USER, tid_b, None, [], amount=15000)
check("apply: without Redis, 'save the budget only' still works", db_budget(tid_b)["targetAmount"] == 15000 and res_c["undoId"] is None, res_c)
with database.SessionLocal() as db:
    try:
        BR.apply(db, None, USER, tid_b, None, ["c1"], amount=15000)
        check("apply: changes without a preview are refused", False)
    except BR.ProposalExpired:
        check("apply: changes without a preview are refused", True)
with database.SessionLocal() as db:
    try:
        BR.apply(db, R2, USER, tid_b, None, [], amount=5)
        check("apply: an out-of-range amount is refused", False)
    except ValueError:
        check("apply: an out-of-range amount is refused", db_budget(tid_b)["targetAmount"] == 15000)

# stale: the plan changed after the preview
R3 = FakeRedis()
tid_s, ids_s = seed(budget=20000)
with database.SessionLocal() as db:
    prop_s = BR.propose(db, R3, USER, tid_s, 6000, ai=FakeAI(cut_candidates(ids_s)), search_fn=search)
with database.SessionLocal() as db:
    db.query(MI.ItineraryActivityModel).filter(MI.ItineraryActivityModel.id == ids_s["amber"]).update({"is_done": True})
    db.commit()
with database.SessionLocal() as db:
    try:
        BR.apply(db, R3, USER, tid_s, prop_s["proposalId"], [prop_s["changes"][0]["id"]])
        check("apply: a plan that changed since the preview is refused", False)
    except BR.StaleProposal:
        check("apply: a plan that changed since the preview is refused, nothing written",
              db_budget(tid_s)["targetAmount"] == 20000 and db_act(ids_s["amber"])["title"] == "Amber Fort")
# someone else's trip / an unknown preview
with database.SessionLocal() as db:
    try:
        BR.apply(db, R3, OTHER, tid_s, prop_s["proposalId"], [])
        check("apply: another user can't use the preview", False)
    except ValueError as e:
        check("apply: another user can't use the preview", "not found" in str(e).lower())
    try:
        BR.apply(db, R3, USER, tid_s, "nope", [])
        check("apply: an unknown preview is expired", False)
    except BR.ProposalExpired:
        check("apply: an unknown preview is expired", True)

# a failing save keeps the preview and changes nothing
R4 = FakeRedis()
tid_f, ids_f = seed(budget=20000)
with database.SessionLocal() as db:
    prop_f = BR.propose(db, R4, USER, tid_f, 6000, ai=FakeAI(cut_candidates(ids_f)), search_fn=search)
with database.SessionLocal() as db:
    with mock.patch("itinerary_service.set_trip_budget_amount", side_effect=RuntimeError("db down")):
        try:
            BR.apply(db, R4, USER, tid_f, prop_f["proposalId"], [prop_f["changes"][0]["id"]])
            check("apply: a failing save raises", False)
        except RuntimeError:
            check("apply: a failing save changes nothing", db_budget(tid_f)["targetAmount"] == 20000 and db_act(ids_f["amber"])["title"] == "Amber Fort")
with database.SessionLocal() as db:
    again = BR.apply(db, R4, USER, tid_f, prop_f["proposalId"], [prop_f["changes"][0]["id"]])
check("apply: ...and the preview is still there to try again", again["applied"] == 1 and db_budget(tid_f)["targetAmount"] == 6000)

# ---------------------------------------------------------------- undo and status
with database.SessionLocal() as db:
    st = BR.status(db, R, USER, tid_a)
check("status: the last apply can be undone", st["lastUndo"] and st["lastUndo"]["undoId"] == res["undoId"] and st["lastUndo"]["changes"] == 2 and st["lastUndo"]["previousAmount"] == 20000, st)
with database.SessionLocal() as db:
    out = BR.undo(db, R, USER, tid_a)
am, lu = db_act(ids_a["amber"]), db_act(ids_a["lunch"])
check("undo: the replaced activity is back", am["title"] == "Amber Fort" and am["estimated_cost_inr"] == 2000 and am["place_id"] is None and am["latitude"] == 26.92, am)
check("undo: the removed activity is back with the same id", lu is not None and lu["title"] == "Lunch at LMB" and lu["day_id"] == f"d1_{tid_a}")
check("undo: the old budget is back", db_budget(tid_a)["targetAmount"] == 20000 and out["restored"] == 2, db_budget(tid_a))
with database.SessionLocal() as db:
    check("undo: nothing left to undo afterwards", BR.status(db, R, USER, tid_a)["lastUndo"] is None)
    try:
        BR.undo(db, R, USER, tid_a, res["undoId"])
        check("undo: used once", False)
    except BR.ProposalExpired:
        check("undo: used once", True)

# undo is refused after a later edit
R5 = FakeRedis()
tid_u, ids_u = seed(budget=20000)
with database.SessionLocal() as db:
    pu = BR.propose(db, R5, USER, tid_u, 6000, ai=FakeAI(cut_candidates(ids_u)), search_fn=search)
    ru = BR.apply(db, R5, USER, tid_u, pu["proposalId"], [pu["changes"][0]["id"]])
with database.SessionLocal() as db:
    db.query(MI.ItineraryActivityModel).filter(MI.ItineraryActivityModel.id == ids_u["amber"]).update({"title": "My own edit"})
    db.commit()
with database.SessionLocal() as db:
    try:
        BR.undo(db, R5, USER, tid_u, ru["undoId"])
        check("undo: refused when the row was edited after", False)
    except BR.StaleProposal:
        check("undo: refused when the row was edited after, nothing written", db_act(ids_u["amber"])["title"] == "My own edit" and db_budget(tid_u)["targetAmount"] == 6000)
with database.SessionLocal() as db:
    try:
        BR.undo(db, R5, OTHER, tid_u, ru["undoId"])
        check("undo: another user can't undo", False)
    except ValueError:
        check("undo: another user can't undo", True)

# ---------------------------------------------------------------- the real mock provider works end to end
mock_ai = ai_provider.MockAIProvider()
tid_m, ids_m = seed(budget=20000)
pm = BR.propose_changes(database.SessionLocal(), tid_m, 6000, ai=mock_ai)
check("the mock provider gives a valid cut (no Google in mock mode)", pm["direction"] == "CUT" and pm["changes"] and pm["reachesTarget"], (pm["plannedAfter"], len(pm["changes"])))
pm2 = BR.propose_changes(database.SessionLocal(), tid_m, 12000, ai=mock_ai)
check("the mock provider gives a valid upgrade within the budget", pm2["direction"] == "UPGRADE" and pm2["plannedAfter"] <= 12000, pm2["plannedAfter"])

print(f"\n{sum(results)}/{len(results)} passed", flush=True)
sys.exit(0 if all(results) else 1)
