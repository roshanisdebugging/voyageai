"""Opening a trip costs a fixed number of queries however many days it has, and answers as before.
Run from backend/: python -m tests.test_trip_open_queries   (TRIP_OPEN_DUMP=file.json writes the responses)"""
import asyncio
import json
import os

from sqlalchemy import event

from tests.fake_billing_setup import _users, check, client, database, finish, new_user

import models_itinerary as mi
from models_trip import TripModel

NOW = "2026-12-01T00:00:00Z"
headers = new_user("tess")
other = new_user("uma")


def make_trip(trip_id, days, per_day):
    with database.SessionLocal() as db:
        db.add(TripModel(id=trip_id, user_id="tess", title="Goa", status="PLANNING", start_date="2027-02-01",
                         end_date="2027-02-05", total_days=days, destination={"name": "Goa"}, travelers=[],
                         budget={"targetAmount": 1000}, created_at=NOW, updated_at=NOW, itinerary_status="READY"))
        db.add(mi.ItineraryModel(id=f"it_{trip_id}", trip_id=trip_id, version=1, status="READY",
                                 created_at=NOW, updated_at=NOW))
        for d in range(1, days + 1):
            day_id = f"{trip_id}_d{d}"
            db.add(mi.ItineraryDayModel(id=day_id, itinerary_id=f"it_{trip_id}", day_number=d,
                                        date=f"2027-02-0{d}", title=f"Day {d}", summary="s"))
            for a in range(per_day):
                db.add(mi.ItineraryActivityModel(id=f"{day_id}_a{a}", day_id=day_id, time_slot=f"{9 + a}:00 AM",
                                                 title=f"Stop {d}.{a}", estimated_cost_inr=100 * a))
        db.commit()


def statements(call):
    seen = []
    hook = lambda conn, cursor, statement, *rest: seen.append(statement)
    event.listen(database.engine, "before_cursor_execute", hook)
    try:
        result = call()
    finally:
        event.remove(database.engine, "before_cursor_execute", hook)
    return result, len(seen)


def ws_itinerary(trip_id):
    async def run():
        with database.SessionLocal() as db:
            from routers import ws_app
            return await ws_app.process_ws_action("trips:get_itinerary", {"trip_id": trip_id}, db, None,
                                                session=(_users["tess"], None, None))
    return asyncio.run(run())


make_trip("trip_small", 2, 3)
make_trip("trip_big", 5, 3)

responses, counts = {}, {}
for name, call in (
    ("ws", lambda t: ws_itinerary(t)),
    ("http_itinerary", lambda t: client.get(f"/api/trips/{t}/itinerary", headers=headers).json()),
    ("http_trip", lambda t: client.get(f"/api/trips/{t}", headers=headers).json()),
):
    for trip in ("trip_small", "trip_big"):
        responses[f"{name}:{trip}"], counts[f"{name}:{trip}"] = statements(lambda: call(trip))

for name in ("ws", "http_itinerary", "http_trip"):
    check(f"{name}: same number of queries for 2 days and 5 days", counts[f"{name}:trip_small"] == counts[f"{name}:trip_big"])
    print(f"     {name}: {counts[f'{name}:trip_small']} queries (2 days), {counts[f'{name}:trip_big']} (5 days)")

days = responses["http_itinerary:trip_big"].get("days") or responses["http_itinerary:trip_big"].get("itinerary", {}).get("days", [])
check("every day keeps its own activities", len(days) == 5 and all(len(d["activities"]) == 3 for d in days)
      and all(a["id"].startswith(d["id"]) for d in days for a in d["activities"]))
check("another user's trip is still refused", client.get("/api/trips/trip_big", headers=other).status_code in (403, 404))

if os.environ.get("TRIP_OPEN_DUMP"):
    with open(os.environ["TRIP_OPEN_DUMP"], "w", encoding="utf-8") as out:
        json.dump(responses, out, sort_keys=True, indent=1, default=str)
finish()
