"""Submit: the plan limit is checked (not counted) and the place pool with opening hours is fetched BEFORE anything
is saved (PLAN.md "Trip AI: open places first", T2 / T7). Google is faked; SQLite; limits on.
Run from backend/: python -m tests.test_trip_create_open_places"""
import os
from datetime import datetime, timedelta, timezone

from tests.fake_billing_setup import check as _check, client, database, finish, new_user


def check(name, cond, detail=""):
    _check(name + (f"  [{detail}]" if detail != "" and not cond else ""), cond)

import trip_lifecycle
trip_lifecycle.PLANNER_AVAILABLE = True   # these checks are about creating trips
from billing import limits
from models_trip import TripModel
from payment_models import UsageEvent
from tests import open_places_fixtures as FX

os.environ["LIMITS_ENABLED"] = "true"
os.environ.pop("DEMO_MODE", None)
search = FX.install()
queued = []
trip_lifecycle.enqueue_itinerary_generation = lambda trip_id: queued.append(trip_id) or True

import main  # noqa: E402
import deps  # noqa: E402


async def _no_limit():
    return True


for limiter in (deps.ai_trip_limiter, deps.places_limiter, deps.general_limiter):
    main.app.dependency_overrides[limiter] = _no_limit


def trip(headers, request_id=None):
    start = FX.thursday_start()
    body = {"destination": FX.AGRA, "startDate": start.isoformat(), "endDate": (start + timedelta(days=2)).isoformat(),
            "tripStyle": ["CULTURE"]}
    if request_id:
        body["clientRequestId"] = request_id
    return client.post("/api/trips", json=body, headers=headers)


def rows(user_id):
    with database.SessionLocal() as db:
        return db.query(TripModel).filter_by(user_id=user_id).all(), \
            db.query(UsageEvent).filter_by(user_id=user_id, feature_key="trips").count()


# ---------------------------------------------------------------- Google down: nothing saved, nothing counted
a = new_user("op_a")
search.down = True
r = trip(a)
trips, counted = rows("op_a")
check("Google unreachable at submit -> 503 with a plain message", r.status_code == 503 and "wasn't made" in r.json()["detail"])
check("... no trip row, nothing counted, nothing queued", trips == [] and counted == 0 and queued == [])

# WS path answers the same 503
with client.websocket_connect("/ws") as ws:
    start = FX.thursday_start()
    ws.send_json({"id": "1", "action": "trips:create", "payload": {
        "destination": FX.AGRA, "startDate": start.isoformat(), "endDate": (start + timedelta(days=2)).isoformat(),
        "token": "op_a"}})
    reply = ws.receive_json()
check("WS trips:create -> 503 too", reply.get("status") == 503 and "wasn't made" in (reply.get("error") or ""), reply)
search.down = False

# ---------------------------------------------------------------- no place with hours: refused, nothing stored
search.empty = True
r = trip(a)
check("empty pool -> 400 'couldn't find places with listed opening hours'", r.status_code == 400
      and "opening hours" in r.json()["detail"])
check("... nothing stored", rows("op_a") == ([], 0))
search.empty = False
FX.OP.STORE = FX.MemStore()          # the hour that empty answers are kept for has passed
search.calls.clear()

# ---------------------------------------------------------------- success: GENERATING, not counted yet
r = trip(a)
trips, counted = rows("op_a")
check("submit -> 201, the trip is GENERATING", r.status_code == 201 and trips and trips[0].itinerary_status == "GENERATING")
check("... not counted until READY", counted == 0)
check("... queued once", queued == [trips[0].id])
check("... the pool is in the cache for the worker (2 base queries + 1 style)", len(search.calls) == 3, search.calls)
calls_before = len(search.calls)
trip(a)
check("a second Agra trip with the same style: no Google call (5-day cache)", len(search.calls) == calls_before)

# ---------------------------------------------------------------- the limit counts trips being made as pending
b = new_user("op_b")                                      # free trial: 5 trips
codes = [trip(b).status_code for _ in range(5)]
r = trip(b)
check("5 trips being made, the 6th is refused (402) though none is counted yet",
      codes == [201] * 5 and r.status_code == 402 and r.json()["used"] == 5 and rows("op_b")[1] == 0, (codes, r.status_code))

with database.SessionLocal() as db:                        # a stuck GENERATING trip (worker died) frees its slot
    old = (datetime.now(timezone.utc) - timedelta(minutes=trip_lifecycle.PENDING_WINDOW_MIN + 5)).isoformat()
    t = db.query(TripModel).filter_by(user_id="op_b").first()
    t.created_at = old
    db.commit()
check("a GENERATING trip older than the window is not pending", trip(b).status_code == 201)

with database.SessionLocal() as db:                        # READY + counted being regenerated: not pending twice
    c_user = new_user("op_c")
    rr = trip(c_user)
    t = db.query(TripModel).filter_by(id=rr.json()["id"]).first()
    t.itinerary_status = "READY"
    trip_lifecycle.count_ready_trip(db, t, first_build=True)
    db.commit()
    t.itinerary_status = "GENERATING"                      # a regenerate
    db.commit()
    check("a counted trip being regenerated is not pending", trip_lifecycle.pending_trips(db, "op_c") == 0
          and limits.usage_summary(db, "op_c")["trips"].used == 1)
    check("count_ready_trip is idempotent", (trip_lifecycle.count_ready_trip(db, t, first_build=False), db.commit(),
                                             limits.usage_summary(db, "op_c")["trips"].used)[2] == 1)

finish()
