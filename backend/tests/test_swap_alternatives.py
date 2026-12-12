"""
Alternatives + swap + undo (swap_engine.py, swap_service.py). App DB = throwaway SQLite, Redis = an in-memory fake, the
Google place pool = injected OpenPlace objects. No network, no model call.

Acceptance checks:
  - across 100 random plans, no returned option ever makes the total go over the budget
  - rule A: when an affordable, not-cheaper option exists, the returned set contains one (the "all downgrades" bug)
  - cost never breaks a tie while the plan is inside its budget (the cost term is 0)
  - no child-unsafe option when the party has a child
  - no match_level == -1 option for a veg party; checkMenu kept for match_level <= 0
  - no option closed at the slot's time
  - swap then undo gives an identical plan (every column of every row of the day)
  - a swap never removes or moves a pinned item; a pinned slot can't be swapped; undo refused after a later edit
  - the worked example (a Rs 25,000 Goa trip) is printed
Run from backend/: python -m tests.test_swap_alternatives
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

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'swap.db')}", connect_args={"check_same_thread": False})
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


# =============================================================== part 1: 100 random plans against the pure engine

def random_plan(rng):
    """One day of 4-6 slots, a pool of candidates, a context. Returns (slot, prev, nxt, candidates, ctx)."""
    n = rng.randint(4, 6)
    start = 9 * 60
    slots = []
    for i in range(n):
        kind = "food" if i in (1, 4) else "sight"
        slots.append(E.Slot(id=f"s{i}", title=f"Stop {i}", kind=kind, start=start, visit=60 if kind == "food" else 90,
                            lat=15.45 + rng.uniform(-0.06, 0.06), lng=73.82 + rng.uniform(-0.06, 0.06),
                            cost=rng.choice([0, 150, 400, 800, 1500, 2500]), place_id=f"cur{i}"))
        start += slots[-1].visit + rng.choice([20, 40, 60, 90])
    idx = rng.randrange(n)
    slot = slots[idx]
    prev = slots[idx - 1] if idx > 0 else None
    nxt = slots[idx + 1] if idx + 1 < n else None
    plan_costs = {s.id: s.cost for s in slots}
    activities = sum(c for c in plan_costs.values() if c)
    fixed = rng.choice([0, 3000, 8000])
    committed = activities + fixed
    mode = rng.choice(["roomy", "tight", "over", "none"])
    budget = {"roomy": committed + rng.randint(2000, 15000), "tight": committed + rng.randint(0, 600),
              "over": max(1, committed - rng.randint(1, 1500)), "none": None}[mode]
    diet = rng.choice([RR.MIXED, RR.VEG, RR.VEG, RR.NON_VEG])
    ctx = E.Context(budget=budget, fixed_cost=fixed, plan_costs=plan_costs, adults=2, children=rng.choice([0, 0, 1, 2]),
                    diet=diet, styles=tuple(rng.sample(["FOODIE", "CULTURE", "NATURE", "ADVENTURE"], rng.randint(0, 2))),
                    taken_place_ids=tuple(s.place_id for s in slots), taken_names=tuple(E.norm_name(s.title) for s in slots))
    food_types = [["restaurant"], ["cafe"], ["restaurant", "vegetarian_restaurant"], ["steak_house", "restaurant"],
                  ["bar", "restaurant"], ["fast_food_restaurant"], ["seafood_restaurant"], ["restaurant", "pure veg"]]
    sight_types = [["museum"], ["park"], ["tourist_attraction"], ["night_club"], ["hindu_temple"], ["amusement_park"],
                   ["bar"], ["beach"], ["art_gallery"]]
    cands = []
    for j in range(rng.randint(8, 24)):
        types = rng.choice(food_types if slot.kind == "food" else sight_types)
        name = rng.choice(["Pure Veg Bhojanalay", "Fisherman's Wharf", "Sky Lounge Bar", "Casa Verde", "Old Fort", "Spice Hut",
                           "Harbour View", "Mango Tree", "Jain Rasoi", "Chicken Shack"]) + f" {j}"
        cands.append(E.Candidate(
            id=f"P{j}", place_id=f"pl{j}", name=name, kind=slot.kind, lat=15.45 + rng.uniform(-0.09, 0.09),
            lng=73.82 + rng.uniform(-0.09, 0.09), types=types, rating=rng.choice([None, 3.4, 3.9, 4.2, 4.5, 4.8]),
            rating_count=rng.choice([None, 12, 140, 900]), cost=rng.choice([0, 100, 250, 400, 700, 1000, 1600, 2600, 4000]),
            cost_estimated=True, open_ok=rng.random() > 0.2, open_until=rng.choice([None, 20 * 60, 21 * 60, 23 * 60]),
            duration=60 if slot.kind == "food" else 90,
            serves_vegetarian=rng.choice([None, None, True, False])))
    return slot, prev, nxt, cands, ctx


rng = random.Random(20261212)
violations = {"over_budget": 0, "rule_a": 0, "child": 0, "diet": 0, "closed": 0, "dup": 0, "count": 0, "all_cheaper": 0}
plans_with_options = 0
check_menu_seen = False
for n in range(100):
    slot, prev, nxt, cands, ctx = random_plan(rng)
    out = E.build_alternatives(slot, cands, ctx, prev, nxt)
    opts = out["options"]
    by_id = {c.id: c for c in cands}
    if len(opts) > E.SHOWN or len({o["id"] for o in opts}) != len(opts):
        violations["count"] += 1
    plans_with_options += 1 if opts else 0
    C = E.cost_total(ctx)
    for o in opts:
        y = by_id[o["id"]]
        if ctx.budget is not None and C - (slot.cost or 0) + o["cost"] > ctx.budget:
            violations["over_budget"] += 1
        if ctx.children and E.is_child_unsafe(y):
            violations["child"] += 1
        if slot.kind == "food" and ctx.diet == RR.VEG and RR.match_level(y.as_place(None), RR.VEG) == -1:
            violations["diet"] += 1
        if not y.open_ok:
            violations["closed"] += 1
        if y.place_id in ctx.taken_place_ids:
            violations["dup"] += 1
        if slot.kind == "food" and ctx.diet != RR.MIXED and RR.match_level(y.as_place(None), ctx.diet) <= 0:
            check_menu_seen = check_menu_seen or bool(o["checkMenu"])
    # rule A, computed independently of the shown set: is there an affordable option that is not cheaper?
    eligible = [c for c in cands if c.kind == slot.kind and E.reject_reason(slot, c, ctx, prev, nxt) is None]
    not_cheaper = [c for c in eligible if (c.cost or 0) >= (slot.cost or 0)]
    if not_cheaper and not any(o["cost"] >= (slot.cost or 0) for o in opts):
        violations["rule_a"] += 1
    if len(opts) >= 3 and all(o["cost_delta"] < 0 for o in opts) and not_cheaper:
        violations["all_cheaper"] += 1
check("100 random plans: no option ever takes the total over the budget", violations["over_budget"] == 0, violations["over_budget"])
check("100 random plans: an affordable not-cheaper option is always in the set when one exists (rule A)",
      violations["rule_a"] == 0 and violations["all_cheaper"] == 0, violations)
check("100 random plans: zero child-unsafe options when the party has a child", violations["child"] == 0, violations["child"])
check("100 random plans: zero match_level == -1 options for a veg party", violations["diet"] == 0, violations["diet"])
check("100 random plans: zero options closed at the slot's time", violations["closed"] == 0, violations["closed"])
check("100 random plans: never a place already in the trip, never more than 4, never a repeat",
      violations["dup"] == 0 and violations["count"] == 0)
check("the random plans really produced options (the checks above are not vacuous)", plans_with_options >= 80, plans_with_options)
check("checkMenu is kept on veg-party food options with match_level <= 0", check_menu_seen)

# cost never breaks a tie while inside the budget: two candidates identical except for the price
slot = E.Slot(id="a", title="Lunch", kind="food", start=13 * 60, visit=60, lat=15.5, lng=73.8, cost=500, place_id="cur")
twin = dict(kind="food", lat=15.5, lng=73.8, types=["restaurant"], rating=4.4, rating_count=300, cost_estimated=True,
            open_ok=True, duration=60)
cheap = E.Candidate(id="c", place_id="pc", name="Twin Cheap", cost=300, **twin)
dear = E.Candidate(id="d", place_id="pd", name="Twin Dear", cost=700, **twin)
roomy = E.Context(budget=20000, fixed_cost=5000, plan_costs={"a": 500})
sc = E.score_parts(slot, cheap, roomy, None, None)["score"], E.score_parts(slot, dear, roomy, None, None)["score"]
check("inside the budget the cost term is zero: equal options score equal whatever they cost", sc[0] == sc[1], sc)
over = E.Context(budget=5400, fixed_cost=5000, plan_costs={"a": 500})
so = E.score_parts(slot, cheap, over, None, None)["score"], E.score_parts(slot, dear, over, None, None)["score"]
check("only when the plan is over budget does the cost term reward the cheaper one", so[0] > so[1], so)

# headroom_limited: only a slightly-too-dear upgrade exists, so the UI is told how many rupees are missing
slot = E.Slot(id="a", title="Lunch", kind="food", start=13 * 60, visit=60, lat=15.5, lng=73.8, cost=500, place_id="cur")
base = dict(kind="food", lat=15.5, lng=73.8, types=["restaurant"], rating=4.2, rating_count=300, cost_estimated=True,
            open_ok=True, duration=60)
near = E.Candidate(id="n", place_id="pn", name="Same-ish", cost=520, **base)
dear = E.Candidate(id="u", place_id="pu", name="Pricier", cost=900, **base)
lim = E.build_alternatives(slot, [near, dear], E.Context(budget=10000, fixed_cost=9400, plan_costs={"a": 500}), None, None)
check("headroom_limited: H=100 cannot fit the +400 upgrade -> flag set with the rupee gap (900 - (500+100) = 300)",
      lim["headroom_limited"] is True and lim["upgrade_gap_inr"] == 300 and lim["headroom_inr"] == 100
      and [o["name"] for o in lim["options"]] == ["Same-ish"], lim)
roomy_out = E.build_alternatives(slot, [near, dear], E.Context(budget=20000, fixed_cost=9400, plan_costs={"a": 500}), None, None)
check("with room the same upgrade is offered and the flag is off",
      roomy_out["headroom_limited"] is False and any(o["bucket"] == "UPGRADE" for o in roomy_out["options"]))

# a veg party is never offered a meat-led place, even when servesVegetarianFood is absent from the pool
slot = E.Slot(id="a", title="Dinner", kind="food", start=19 * 60, visit=60, lat=15.5, lng=73.8, cost=800, place_id="cur")
mk = dict(kind="food", lat=15.5, lng=73.8, rating=4.6, rating_count=500, cost=800, cost_estimated=True, open_ok=True,
          duration=60, serves_vegetarian=None)
meaty = [E.Candidate(id="m1", place_id="m1", name="The Prime Steakhouse", types=["steak_house", "restaurant"], **mk),
         E.Candidate(id="m2", place_id="m2", name="Harbour Catch", types=["seafood_restaurant", "restaurant"], **mk),
         E.Candidate(id="m3", place_id="m3", name="Murgh Mahal", types=["restaurant"], **mk),
         E.Candidate(id="m4", place_id="m4", name="Smoke Pit", types=["barbecue_restaurant"], **mk),
         E.Candidate(id="m5", place_id="m5", name="Chicken Tikka Junction", types=["restaurant"], **mk)]
neutral = [E.Candidate(id="n1", place_id="n1", name="Casa Verde", types=["restaurant"], **mk),
           E.Candidate(id="n2", place_id="n2", name="Veg Chicken Corner", types=["vegetarian_restaurant", "restaurant"], **mk)]
vctx = E.Context(budget=30000, fixed_cost=5000, plan_costs={"a": 800}, diet=RR.VEG)
vres = E.build_alternatives(slot, meaty + neutral, vctx, None, None)
got = {o["id"] for o in vres["options"]}
check("veg party: no steakhouse / seafood / barbecue / meat-named place, servesVegetarianFood absent",
      not got & {"m1", "m2", "m3", "m4", "m5"} and vres["rejected"].get("diet", 0) == 5, (got, vres["rejected"]))
check("veg party: an unknown place keeps checkMenu, a pure-veg one with a meat word is allowed",
      got == {"n1", "n2"} and {o["id"]: o["checkMenu"] for o in vres["options"]}["n1"] is True, got)
mres = E.build_alternatives(slot, meaty + neutral, E.Context(budget=30000, fixed_cost=5000, plan_costs={"a": 800}, diet=RR.MIXED), None, None)
check("a mixed party still sees them (only a veg party is filtered)", {"m1", "m2"} <= {o["id"] for o in mres["options"]} or len(mres["options"]) == 4)

# the why line: advantages first, the trade-off after, nothing hidden, nothing invented
ylike = E.Candidate(id="y", place_id="y", name="Y", kind="sight", lat=None, lng=None, rating=4.3)
w = E.why_text({"extra_min": -13, "preference": 0.9}, ylike, 4.5, 0, "SIMILAR", 600)
check("why: '13 min less driving and fits your trip style, though rated 4.3 vs 4.5'",
      w == "13 min less driving and fits your trip style, though rated 4.3 vs 4.5", w)
w2 = E.why_text({"extra_min": 0, "preference": 0.5}, E.Candidate(id="z", place_id="z", name="Z", kind="sight", lat=None, lng=None, rating=None),
                None, 1200, "UPGRADE", 600)
check("why: a pricier option names the extra cost and no invented upside", w2 == "₹1,200 more", w2)

# =============================================================== part 2: the real service on SQLite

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


tid, itin, ids = seed()
redis = FakeRedis()
with database.SessionLocal() as db:
    res = S.alternatives(db, USER, itin, ids["fort"], pool=POOL)
    opts = res["options"]
    check("GET alternatives: current, options, headroom and totals come back", res["current"]["name"] == "Fort Aguada"
          and isinstance(res["headroom_inr"], int) and res["totals"]["budget"] == 25000, res["totals"])
    check("shown set: at most 4, ordered by score (highest first)",
          0 < len(opts) <= 4 and [o["score"] for o in opts] == sorted((o["score"] for o in opts), reverse=True),
          [(o["name"], o["bucket"], o["cost_delta"]) for o in opts])
    check("a closed-by-noon market is never offered for the 3 PM slot", all(o["name"] != "Morning Market (closed by noon)" for o in opts))
    check("the booked sunset spot and the day's other stops are never offered (already in the trip)",
          all(o["name"] not in ("Panaji Heritage Walk", "Fort Aguada") for o in opts))
    check("every option has name, image key, cost_delta, score_delta key, badges and a why",
          all({"name", "image", "cost_delta", "score_delta", "badges", "why"} <= set(o) and o["why"] for o in opts))
    check("not an all-cheaper list: at least one option costs the same or more", any(o["cost_delta"] >= 0 for o in opts),
          [o["cost_delta"] for o in opts])
    check("costs of options are labelled as estimates", all(o["costEstimated"] for o in opts))

    # a pinned slot can't be swapped
    try:
        S.alternatives(db, USER, itin, ids["sunset"], pool=POOL)
        check("a pinned (booked) slot is refused", False)
    except S.SwapError as e:
        check("a pinned (booked) slot is refused with 409", e.status == 409 and e.code == "slot_pinned")
    # another user's trip is refused
    try:
        S.alternatives(db, "someone_else", itin, ids["fort"], pool=POOL)
        check("another user's slot is refused", False)
    except S.SwapError as e:
        check("another user's trip is refused (404)", e.status == 404)

    # swap, then undo = identical plan
    before = day_state(db, tid)
    before_other_day = day_state(db, tid, 2)
    pick = opts[0]
    out = S.swap(db, redis, USER, itin, ids["fort"], pick["id"], pool=POOL)
    after = day_state(db, tid)
    changed = [r for r, b in zip(after, before) if r != b]
    check("swap: the slot now holds the chosen place at its estimated cost",
          next(r for r in after if r["id"] == ids["fort"])["title"] == pick["name"]
          and next(r for r in after if r["id"] == ids["fort"])["estimated_cost_inr"] == pick["cost"])
    check("swap: totals stay inside the budget", out["totals"]["committed"] <= out["totals"]["budget"], out["totals"])
    sunset_before = next(r for r in before if r["id"] == ids["sunset"])
    sunset_after = next(r for r in after if r["id"] == ids["sunset"])
    check("swap never removes or moves a pinned item", sunset_before == sunset_after and len(after) == len(before))
    check("swap never touches another day", day_state(db, tid, 2) == before_other_day)
    check("plan_diff names the change", out["plan_diff"]["changed"][0]["after"]["name"] == pick["name"])
    undone = S.undo(db, redis, USER, itin)
    check("undo restores the day exactly (every column of every row)", day_state(db, tid) == before)
    check("undo reports totals again", undone["totals"] == res["totals"], undone["totals"])
    try:
        S.undo(db, redis, USER, itin)
        check("a second undo has nothing to undo", False)
    except S.SwapError as e:
        check("a second undo has nothing to undo (404)", e.status == 404)

    # undo is refused when the day was edited since
    S.swap(db, redis, USER, itin, ids["fort"], pick["id"], pool=POOL)
    a = db.query(MI.ItineraryActivityModel).filter_by(id=ids["museum"]).first()
    a.title = "Edited later"
    db.commit()
    try:
        S.undo(db, redis, USER, itin)
        check("undo after a later edit is refused", False)
    except S.SwapError as e:
        check("undo after a later edit is refused (409)", e.status == 409 and e.code == "day_changed")

    # a stale / forged option id never goes through
    try:
        S.swap(db, redis, USER, itin, ids["lunch"], "P04", pool=POOL)   # a trek (a sight) for a lunch slot
        check("an option that isn't valid for this slot is refused", False)
    except S.SwapError as e:
        check("an option that isn't valid for this slot is refused", e.status in (404, 409), e.code)

# re-timing: a swap to a far place pushes the next free slot later and a pinned one raises a warning, never a drop
tid2, itin2, ids2 = seed()
with database.SessionLocal() as db:
    far = place("P99", "Dudhsagar Far Trek", 15.3144, 74.3143, ["tourist_attraction"], 4.9)
    pool = POOL + [far]
    ctx_before = day_state(db, tid2)
    try:
        out = S.swap(db, FakeRedis(), USER, itin2, ids2["fort"], "P99", pool=pool)
        warn_codes = [w["code"] for w in out["warnings"]]
        check("a far swap is refused by the route filter (it can't fit before the booked stop), not silently squeezed in", False, warn_codes)
    except S.SwapError as e:
        check("a far swap is refused by the route filter (it can't fit before the booked stop)", e.code == "option_route", e.code)
    check("the refused swap changed nothing", day_state(db, tid2) == ctx_before)

# engine re-timing on its own: a later free slot shifts, a pinned one warns, nothing is dropped
sl = [E.Slot("a", "A", "sight", 9 * 60, 90, 15.50, 73.80, 100), E.Slot("b", "B", "sight", 11 * 60, 90, 15.50, 73.80, 100),
      E.Slot("c", "C", "sight", 13 * 60, 90, 15.50, 73.80, 100, pinned=True)]
moved, warns = E.retime_day(sl, 0, 150, (15.50, 73.80))
check("re-time: a following free slot shifts later by what the longer visit needs", moved.get("b", 0) > 11 * 60, moved)
check("re-time: a pinned slot is never moved, and the clash is a warning", "c" not in moved
      and any(w["slot_id"] == "c" and w["code"] == "pinned_conflict" for w in warns), warns)
moved, warns = E.retime_day(sl[:2], 0, 150, (15.50, 73.80), open_fn=lambda s, start: False)
check("re-time: a slot that would be closed on arrival is reported in warnings, not dropped",
      any(w["code"] == "closed_before_arrival" for w in warns) and "b" in moved, warns)

# family trip: no child-unsafe option on the real service
tid3, itin3, ids3 = seed(children=1)
with database.SessionLocal() as db:
    r1 = S.alternatives(db, USER, itin3, ids3["dinner"], pool=POOL)
    r2 = S.alternatives(db, USER, itin3, ids3["fort"], pool=POOL)
    names = [o["name"] for o in r1["options"] + r2["options"]]
    check("family trip (1 child): no bar or night club among the options", not any(n in names for n in ("Sky Lounge Bar", "Arpora Night Club")), names)

# veg party on the real service: the confirmed-non-veg place is never offered, checkMenu is shown
tid4, itin4, ids4 = seed()
with database.SessionLocal() as db:
    t = db.query(models_trip.TripModel).filter_by(id=tid4).first()
    t.preferences_snapshot_json = json.dumps({"travelStyles": ["FOODIE"], "dietaryPreferences": ["VEGETARIAN"]})
    db.commit()
    rv = S.alternatives(db, USER, itin4, ids4["dinner"], pool=POOL)
    names = [o["name"] for o in rv["options"]]
    check("veg party: the options include no place with match_level == -1", all(
        RR.match_level({"name": o["name"], "types": next(p.types for p in POOL if p.ref == o["id"])}, RR.VEG) != -1
        for o in rv["options"]), names)
    check("veg party: a place with no veg evidence carries checkMenu", any(o["checkMenu"] for o in rv["options"])
          or all(RR.match_level({"name": o["name"], "types": next(p.types for p in POOL if p.ref == o["id"])}, RR.VEG) > 0
                 for o in rv["options"]), [(o["name"], o["checkMenu"]) for o in rv["options"]])

# headroom_limited: a tight budget cannot fit any upgrade
tid5, itin5, ids5 = seed(budget=14000)
with database.SessionLocal() as db:
    rt = S.alternatives(db, USER, itin5, ids5["dinner"], pool=POOL)
    print("   tight budget:", rt["totals"], "limited:", rt["headroom_limited"], "gap:", rt["upgrade_gap_inr"],
          [(o["name"], o["bucket"], o["cost_delta"]) for o in rt["options"]])
    check("tight budget: every option still fits (cost <= current + headroom)",
          all(o["cost"] <= (2200 + rt["headroom_inr"]) for o in rt["options"]))

# =============================================================== the worked example (printed for the report)
print("\n=== WORKED EXAMPLE: Rs 25,000 Goa trip, 3 days, 2 adults, day 1 afternoon slot 'Fort Aguada' (Rs 600) ===")
tid6, itin6, ids6 = seed()
with database.SessionLocal() as db:
    ex = S.alternatives(db, USER, itin6, ids6["fort"], pool=POOL)
    print("totals before:", json.dumps(ex["totals"]), "| headroom:", ex["headroom_inr"], "| limited:", ex["headroom_limited"])
    for o in ex["options"]:
        print(f"  {o['bucket']:8} {o['name']:34} cost {o['cost']:>5} ({o['cost_delta']:+d}) score {o['score']:5.1f} "
              f"Δscore {o['score_delta']} badges {o['badges']}\n           why: {o['why']}")
    best = next((o for o in ex["options"] if o["bucket"] == "UPGRADE"), ex["options"][0])
    sw = S.swap(db, FakeRedis(), USER, itin6, ids6["fort"], best["id"], pool=POOL)
    print("swapped to:", best["name"], "| diff:", json.dumps(sw["plan_diff"]["changed"]))
    print("totals after:", json.dumps(sw["totals"]), "| warnings:", sw["warnings"])

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
