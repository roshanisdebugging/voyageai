"""No itinerary planner at the moment. Creating a trip is refused up front with 410 "no_planner" (HTTP and WS): no Google
call, nothing saved, queued or counted. A generation job already in the queue fails cleanly with the same reason: a new trip is deleted, not
counted, and its URL answers 410 with the reason for an hour (another user: 404); a regenerate keeps the old plan; the
real worker loop publishes the FAILED event.
Google is faked; SQLite + local Redis. Run from backend/: python -m tests.test_no_planner"""
import json
import os
from datetime import timedelta

from tests.fake_billing_setup import check as _check, client, database, finish, new_user

import itinerary_service as svc
import main
import deps  # noqa: E402
import trip_actions
import trip_lifecycle
from billing import limits
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel
from models_trip import TripModel
from tests import open_places_fixtures as FX

MESSAGE = "Trip planning is being rebuilt and isn't available yet. This trip wasn't made or counted."


def check(name, cond, detail=""):
    _check(name + (f"  [{detail}]" if detail != "" and not cond else ""), cond)


async def _no_limit():
    return True


os.environ["LIMITS_ENABLED"] = "true"
os.environ.pop("DEMO_MODE", None)
search = FX.install()
for limiter in (deps.ai_trip_limiter, deps.places_limiter, deps.general_limiter):
    main.app.dependency_overrides[limiter] = _no_limit
QUEUED = []
trip_lifecycle.enqueue_itinerary_generation = lambda trip_id: QUEUED.append(trip_id) or True
START = FX.thursday_start()


def new_trip(user):
    r = client.post("/api/trips", headers=user, json={
        "destination": FX.AGRA, "startDate": START.isoformat(), "endDate": (START + timedelta(days=2)).isoformat(),
        "tripStyle": ["CULTURE"]})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def trip_row(trip_id):
    with database.SessionLocal() as db:
        return db.query(TripModel).filter_by(id=trip_id).first()


def titles(trip_id):
    with database.SessionLocal() as db:
        return sorted(a.title for a in db.query(ItineraryActivityModel).join(ItineraryDayModel, ItineraryDayModel.id == ItineraryActivityModel.day_id)
                      .join(ItineraryModel, ItineraryModel.id == ItineraryDayModel.itinerary_id).filter(ItineraryModel.trip_id == trip_id))


def used(user_id):
    with database.SessionLocal() as db:
        return limits.usage_summary(db, user_id)["trips"].used


# ---------------------------------------------------------------- creating is refused before anything happens
u = new_user("np_new")
BODY = {"destination": FX.AGRA, "startDate": START.isoformat(), "endDate": (START + timedelta(days=2)).isoformat(), "tripStyle": ["CULTURE"]}
for path in ("/api/trips", "/trips"):
    r = client.post(path, headers=u, json=BODY)
    check(f"POST {path} -> 410 with the message and the X-Trip-Failure header", r.status_code == 410 and r.json() == {"detail": MESSAGE}
          and r.headers.get("X-Trip-Failure") == "no_planner", (r.status_code, r.text[:160]))
with client.websocket_connect("/ws/app") as ws:
    ws.send_json({"id": "1", "action": "trips:create", "payload": {**BODY, "token": "np_new"}})
    reply = ws.receive_json()
check("WS trips:create -> 410 with the message", reply["status"] == 410 and reply["error"] == MESSAGE, reply)
check("no Google call", search.calls == [], search.calls)
with database.SessionLocal() as db:
    check("no trip saved, nothing queued, nothing counted", db.query(TripModel).count() == 0 and QUEUED == [] and used("np_new") == 0)

# ---------------------------------------------------------------- a job already in the queue, through the real worker loop
trip_lifecycle.PLANNER_AVAILABLE = True     # only to make the trips below
import worker  # noqa: E402

EVENTS = []


class OneJob:
    """The queue: one job, then the loop stops."""

    def __init__(self, trip_id):
        self.job = json.dumps({"action": "GENERATE_ITINERARY", "trip_id": trip_id})

    def brpop(self, keys, timeout=0):
        worker.running = False
        return (keys[-1], self.job)

    def set(self, *a, **k):
        return True


def run_worker(trip_id):
    EVENTS.clear()
    worker.redis_conn, worker.running = OneJob(trip_id), True
    worker.start_worker()
    return list(EVENTS)


worker.SessionLocal = database.SessionLocal
worker.sweep_billing_events = lambda: None
worker.publish_trip_event = lambda **kw: EVENTS.append(kw)

u = new_user("np_a")
tid = new_trip(u)
check("the trip is GENERATING with one job queued", QUEUED == [tid] and trip_row(tid).itinerary_status == "GENERATING")
events = run_worker(tid)
check("the worker publishes one FAILED event: no_planner, deleted, the owner and the plain message", events == [
    {"trip_id": tid, "status": "FAILED", "event_type": "ITINERARY_READY", "reason": "no_planner", "deleted": True,
     "user_id": "np_a", "message": MESSAGE}], events)
check("the new trip is deleted and not counted", trip_row(tid) is None and used("np_a") == 0, used("np_a"))
for url in (f"/api/trips/{tid}", f"/api/trips/{tid}/itinerary"):
    r = client.get(url, headers=u)
    check(f"{url.replace(tid, '<id>')} answers 410 with the message", r.status_code == 410 and r.json()["detail"] == MESSAGE
          and r.headers.get("X-Trip-Failure") == "no_planner", (r.status_code, r.text[:160]))
other = new_user("np_other")
check("another user gets a plain 404, not the reason", client.get(f"/api/trips/{tid}", headers=other).status_code == 404)
check("a job for a trip that doesn't exist: None, no event", run_worker("trip_gone") == [])

# ---------------------------------------------------------------- regenerate: the old plan stays
u = new_user("np_b")
tid = new_trip(u)
with database.SessionLocal() as db:
    db.add(ItineraryModel(id="itin_np", trip_id=tid, version=1, status="READY", provider_name="OPENAI", created_at="t", updated_at="t"))
    db.add(ItineraryDayModel(id="day_np", itinerary_id="itin_np", day_number=1, date=START.isoformat(), title="D1", summary=""))
    db.add(ItineraryActivityModel(id="act_np", day_id="day_np", time_slot="09:00 AM", title="Agra Fort", activity_type="SIGHTSEEING", location_name="Agra Fort"))
    db.query(TripModel).filter_by(id=tid).update({"itinerary_status": "READY"})
    db.commit()
    import task_queue
    task_queue.enqueue_itinerary_generation = lambda trip_id: QUEUED.append(trip_id) or True
    out = trip_actions.regenerate_itinerary(db, "np_b", tid)
check("regenerate is queued as before", out["status"] == "GENERATING" and QUEUED[-1] == tid)
events = run_worker(tid)
check("regenerate fails: the trip is READY again with its old plan", trip_row(tid).itinerary_status == "READY" and titles(tid) == ["Agra Fort"])
check("... the event says no_planner and not deleted", len(events) == 1 and events[0]["reason"] == "no_planner" and events[0]["deleted"] is False, events)
check("... the itinerary still opens", client.get(f"/api/trips/{tid}/itinerary", headers=u).status_code == 200)


# ---------------------------------------------------------------- a database error: FAILED, never raised
class BrokenDb:
    def query(self, *a):
        raise RuntimeError("db down")

    def rollback(self):
        pass

    def close(self):
        pass


check("a database error: FAILED, not raised", svc.process_async_itinerary_generation("trip_x", BrokenDb) == "FAILED"
      and svc.FAILURES.pop("trip_x")["deleted"] is False)

finish()
