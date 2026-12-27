"""Plan limits (billing/limits.py). Run from backend/: python -m tests.test_billing_limits
SQLite and the fake Razorpay. The 20-a-minute cases need Redis and are skipped without it."""
import os
import uuid
from datetime import date, timedelta

from tests.fake_billing_setup import (NOW, activate, check, client, database, deliver, finish, main, new_user, pm,
                                      status, subscribe)

import demo
import deps
import services.google_maps_service as maps
import tour_guide_service
from billing import limits
from fastapi import HTTPException
from models_trip import TripModel
from routers import ws_app
from trip_lifecycle import today_ist

os.environ["LIMITS_ENABLED"] = "true"
os.environ.pop("DEMO_MODE", None)

# No Redis jobs, no AI: only the checks in front of them are under test.
import trip_lifecycle  # noqa: E402
trip_lifecycle.PLANNER_AVAILABLE = True   # these checks are about creating trips

import open_places  # noqa: E402

open_places.enabled = lambda: False    # no Google here (the place pool has its own tests)


def _worker_makes_it_ready(trip_id):
    """Stands in for the worker: the trip becomes READY and is counted then (PLAN.md T7)."""
    with database.SessionLocal() as db:
        t = db.query(TripModel).filter(TripModel.id == trip_id).first()
        t.itinerary_status = "READY"
        trip_lifecycle.count_ready_trip(db, t, first_build=True)
        db.commit()
    return True


trip_lifecycle.enqueue_itinerary_generation = _worker_makes_it_ready
ai_calls = []
tour_guide_service.process_concierge_message = lambda **kw: ai_calls.append(1) or {"reply": "ok"}


async def _no_limit():
    return True


for limiter in (deps.ai_trip_limiter, deps.places_limiter, deps.general_limiter):
    main.app.dependency_overrides[limiter] = _no_limit
ws_app.check_ws_rate_limit = lambda *args: _no_limit()   # the connection's general limit
real_rate_check = limits._check_chat_rate
limits._check_chat_rate = lambda user_id: None


def trip(headers, days=1, request_id=None):
    start = today_ist() + timedelta(days=5)
    body = {"destination": {"name": "Jaipur", "country": "India", "latitude": 26.9, "longitude": 75.8},
            "startDate": start.isoformat(), "endDate": (start + timedelta(days=days - 1)).isoformat()}
    if request_id:
        body["clientRequestId"] = request_id
    return client.post("/api/trips", json=body, headers=headers)


def used(user_id, feature):
    with database.SessionLocal() as db:
        return limits.usage_summary(db, user_id)[feature].used


def spend(user_id, feature, count):
    with database.SessionLocal() as db:
        for _ in range(count):
            limits.consume(db, user_id, feature, uuid.uuid4().hex)
            db.commit()


def chat(headers, path="/api/tour-guide/chat"):
    return client.post(path, json={"message": "hello"}, headers=headers)


def ws_chat(name):
    with client.websocket_connect("/ws") as socket:
        socket.send_json({"id": "1", "action": "tour_guide:chat", "payload": {"message": "hello", "token": name}})
        return socket.receive_json()


# ---------------------------------------------------------------- free trial
a = new_user("free_a")
check("3 days allowed on free", trip(a, days=3).status_code == 201)
r = trip(a, days=4)
check("4 days on free is 402", r.status_code == 402 and r.json()["feature"] == "trip_max_days")
codes = [trip(a).status_code for _ in range(4)]
check("5 free trips allowed", codes == [201] * 4)
r = trip(a)
body = r.json()
check("6th trip is 402 with the payload", r.status_code == 402 and body["code"] == "PLAN_LIMIT"
      and (body["feature"], body["limit"], body["used"], body["plan_code"], body["upgrade_to"], body["resets_at"])
      == ("trips", 5, 5, "FREE_TRIAL", "PRO_MONTHLY", None) and body["detail"])
with database.SessionLocal() as db:
    check("the refused trip was not saved", db.query(TripModel).filter_by(user_id="free_a").count() == 5)

b = new_user("free_b")
first, again = trip(b, request_id="req-1"), trip(b, request_id="req-1")
check("replayed clientRequestId is one trip, counted once",
      first.json()["id"] == again.json()["id"] and used("free_b", "trips") == 1)
with database.SessionLocal() as db:
    db.query(TripModel).filter_by(user_id="free_b").delete()
    db.commit()
trip(b, request_id="req-1")
check("reusing the id after deleting the trip still counts", used("free_b", "trips") == 2)

# ---------------------------------------------------------------- editing dates
trip_id = trip(b, days=3).json()["id"]
start = today_ist() + timedelta(days=5)
r = client.patch(f"/api/trips/{trip_id}", json={"endDate": (start + timedelta(days=3)).isoformat()}, headers=b)
check("lengthening past the cap is 402", r.status_code == 402)
r = client.patch(f"/api/trips/{trip_id}", json={"endDate": (start + timedelta(days=1)).isoformat()}, headers=b)
check("shortening is allowed", r.status_code == 200)
r = client.patch(f"/api/trips/{trip_id}", json={"endDate": "soon"}, headers=b)
check("a date that can't be read is 400", r.status_code == 400)

# ---------------------------------------------------------------- chat messages
c = new_user("free_c")
spend("free_c", "chat_messages", 96)
sends = [chat(c).status_code, chat(c, "/api/chat").status_code,
         chat(c, "/api/tour-guide/chat").status_code, ws_chat("free_c")["status"]]
check("97th to 100th message allowed", sends == [200] * 4)
before = len(ai_calls)
refused = [chat(c).status_code, chat(c, "/api/chat").status_code, chat(c, "/api/tour-guide/chat/stream").status_code,
           chat(c, "/api/ai/concierge").status_code]
check("101st message is 402 on every HTTP route", refused == [402] * 4)
frame = ws_chat("free_c")
check("and over the WebSocket, with the same payload", frame["status"] == 402 and frame["error_code"] == "PLAN_LIMIT"
      and frame["data"]["feature"] == "chat_messages")
check("a refused message never reaches the AI", len(ai_calls) == before)

# ---------------------------------------------------------------- place details
google = []


async def fake_details(place_id, full=False):
    google.append(place_id)
    return {"place_id": place_id}


maps.get_place_details = fake_details
PLACE = {"place_id": "ChIJxxxxTestPlaceId_1234"}
r = client.get("/api/places/details", params=PLACE, headers=c)
check("free: place details is 402 without a Google call", r.status_code == 402 and not google)
r = client.get("/api/places/details", params=PLACE)
check("guest: same", r.status_code == 402 and not google)

# ---------------------------------------------------------------- paid plan, no carry-over
d = new_user("paid_d")
for _ in range(4):
    trip(d)
spend("paid_d", "chat_messages", 7)
activate(d)
check("a new plan starts from zero",
      used("paid_d", "trips") == 0 and used("paid_d", "chat_messages") == 0)
check("status shows usage", status(d)["usage"]["trips"]["limit"] == 3 and status(d)["usage"]["trips"]["used"] == 0
      and status(d)["usage"]["trips"]["resets_at"])
r = client.get("/api/places/details", params=PLACE, headers=d)
check("Standard: place details is 200", r.status_code == 200 and google)
check("Standard: 16 days is 402", trip(d, days=16).status_code == 402)
codes = [trip(d, days=15).status_code, trip(d).status_code, trip(d).status_code]
check("Standard: 15 days and 3 trips allowed", codes == [201] * 3)
check("Standard: 4th trip this month is 402", trip(d).status_code == 402)
deliver("subscription.charged", next(iter([r_.gateway_subscription_id for r_ in
        database.SessionLocal().query(pm.UserSubscription).filter_by(user_id="paid_d", status="ACTIVE")])))
check("a renewal does not reset the month", used("paid_d", "trips") == 3)

client.post("/api/billing/change-plan", json={"plan_code": "PRO_MONTHLY"}, headers=d)
with database.SessionLocal() as db:
    new_id = db.query(pm.UserSubscription).filter_by(user_id="paid_d", status="SCHEDULED").one().gateway_subscription_id
deliver("subscription.authenticated", new_id)
check("before the switch date Standard's limits apply", trip(d).status_code == 402
      and status(d)["plan_code"] == "STANDARD_MONTHLY")
deliver("subscription.activated", new_id)
check("Pro counts from zero", status(d)["plan_code"] == "PRO_MONTHLY" and used("paid_d", "trips") == 0)

# ---------------------------------------------------------------- monthly reset
e = new_user("paid_e")
activate(e)
spend("paid_e", "trips", 3)
check("month used up", trip(e).status_code == 402)
with database.SessionLocal() as db:
    last_month = (date.today().replace(day=1) - timedelta(days=1)).replace(day=1)
    db.query(pm.UsageEvent).filter_by(user_id="paid_e").update({"period_start": last_month})
    db.commit()
check("resets next month", trip(e).status_code == 201)

# ---------------------------------------------------------------- exemptions and the switch
real_is_demo = demo._is_demo_user
demo._is_demo_user = lambda user_id: user_id == "free_a"
check("the demo account is exempt", trip(a, days=10).status_code == 201)
demo._is_demo_user = real_is_demo
try:                                   # the demo account's own daily counter would block the next run
    from redis_client import redis_conn as _redis
    _redis.delete(demo._key("trips", "free_a"), demo._key("itinerary", "free_a"))
except Exception:
    pass

os.environ["LIMITS_ENABLED"] = "false"
before = used("free_c", "chat_messages")
check("switched off: nothing is blocked", chat(c).status_code == 200 and trip(a, days=10).status_code == 201
      and client.get("/api/places/details", params=PLACE, headers=c).status_code == 200)
check("switched off: usage is still recorded", used("free_c", "chat_messages") == before + 1)

from sqlalchemy import event  # noqa: E402


def count_statements(call):
    seen = []
    hook = lambda conn, cursor, statement, *rest: seen.append(statement)
    event.listen(database.engine, "before_cursor_execute", hook)
    try:
        call()
    finally:
        event.remove(database.engine, "before_cursor_execute", hook)
    return len(seen)


new_user("free_z")


def consume_once(request_id):
    with database.SessionLocal() as db:
        limits.consume(db, "free_z", "chat_messages", request_id)
        db.commit()


before = used("free_z", "chat_messages")
check("switched off: counting a message is 1 statement", count_statements(lambda: consume_once("same-id")) == 1)
consume_once("same-id")
check("switched off: the same request id counts once", used("free_z", "chat_messages") == before + 1)
os.environ["LIMITS_ENABLED"] = "true"
check("switched on: a repeated request id still counts once", (consume_once("same-id"), used("free_z", "chat_messages"))[1] == before + 1)
check("switched on: counting a message is at most 5 statements", count_statements(lambda: consume_once("new-id")) <= 5)

# ---------------------------------------------------------------- 20 a minute (needs Redis)
from redis_client import redis_conn  # noqa: E402

try:
    redis_conn.ping()
except Exception:
    print("SKIP 20-a-minute cap: Redis is not running")
else:
    limits._check_chat_rate = real_rate_check
    name = f"rate_{uuid.uuid4().hex[:8]}"
    f = new_user(name)
    paths = ["/api/tour-guide/chat", "/api/chat"]
    codes = [chat(f, paths[i % 2]).status_code for i in range(18)] + [ws_chat(name)["status"] for _ in range(2)]
    check("20 messages in a minute allowed, sent in a mix of ways", codes == [200] * 20)
    over = [chat(f).status_code, chat(f, "/api/chat").status_code, chat(f, "/api/tour-guide/chat/stream").status_code,
            chat(f, "/api/ai/concierge").status_code, ws_chat(name)["status"]]
    check("the 21st is 429 however it is sent", over == [429] * 5)
    check("refused by the cap: not counted", used(name, "chat_messages") == 20)
    redis_conn.delete(f"rl:ws:chat:{name}")

finish()
