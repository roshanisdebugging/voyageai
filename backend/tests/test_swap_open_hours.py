"""Swaps with opening hours on (PLAN.md "Trip AI: open places first", T4): the swap modal and the concierge offer only
Google places open at the activity's date and slot (same kind, not already in the trip); every swap path (swap-execute,
the concierge swap / PATCH mutation, WS trips:swap_activity) refuses a closed place with 409 and an unreachable Google
with 503, keeps the activity's own time slot, and saves Google's place_id / coordinates / hours_status.
Agra trip Thu / Fri (Taj Mahal closed) / Sat. Google and the model are faked; SQLite.
Run from backend/: python -m tests.test_swap_open_hours"""
import json
import uuid
from datetime import timedelta

from tests.fake_billing_setup import check as _check, client, database, finish, new_user


def check(name, cond, detail=""):
    _check(name + (f"  [{detail}]" if detail != "" and not cond else ""), cond)


import ai_provider  # noqa: E402
import main  # noqa: E402
import deps  # noqa: E402
import models_itinerary as MI  # noqa: E402
import models_trip  # noqa: E402
from tests import open_places_fixtures as FX  # noqa: E402

search = FX.install()


async def _no_limit():
    return True


for limiter in (deps.ai_trip_limiter, deps.places_limiter, deps.general_limiter):
    main.app.dependency_overrides[limiter] = _no_limit

START = FX.thursday_start()


def seed(user):
    """Thu: Agra Fort 10 AM (pid_fort). Fri: Heritage Walk 10 AM, Rooftop Dinner 8 PM.
    Sat: Taj Mahal 7 AM (pid_taj), Sunset Cruise 6 PM."""
    tid = f"trip_{uuid.uuid4().hex[:10]}"
    itin = f"it_{tid}"
    ids = {}
    with database.SessionLocal() as db:
        db.add(models_trip.TripModel(
            id=tid, user_id=user, title="Agra Trip", status="PLANNING", itinerary_status="READY",
            start_date=START.isoformat(), end_date=(START + timedelta(days=2)).isoformat(), total_days=3,
            destination_json=json.dumps(FX.AGRA), travelers_json=json.dumps([{"id": "t1", "type": "ADULT"}]),
            preferences_snapshot_json=json.dumps({"travelStyles": ["CULTURE"]}),
            budget_json=json.dumps({"level": "MODERATE", "targetAmount": 20000, "currency": "INR"}),
            created_at="2026-11-01", updated_at="2026-11-01"))
        db.add(MI.ItineraryModel(id=itin, trip_id=tid, version=1, status="READY", provider_name="OPENAI", created_at="x", updated_at="x"))
        for n in range(1, 4):
            db.add(MI.ItineraryDayModel(id=f"d{n}_{tid}", itinerary_id=itin, day_number=n,
                                        date=(START + timedelta(days=n - 1)).isoformat(), title=f"Day {n}"))
        spec = [("fort", 1, "10:00 AM", "Agra Fort", "SIGHTSEEING", "pid_fort_00000"),
                ("walk", 2, "10:00 AM", "Heritage Walk", "SIGHTSEEING", None),
                ("dinner", 2, "08:00 PM", "Rooftop Dinner", "DINING", None),
                ("taj", 3, "07:00 AM", "Taj Mahal", "SIGHTSEEING", "pid_taj_000000"),
                ("cruise", 3, "06:00 PM", "Sunset Cruise", "SIGHTSEEING", None)]
        for key, day, slot, title, typ, pid in spec:
            ids[key] = f"{key}_{tid}"
            db.add(MI.ItineraryActivityModel(id=ids[key], day_id=f"d{day}_{tid}", time_slot=slot, title=title,
                                             description=f"About {title}", activity_type=typ, location_name=title,
                                             latitude=27.17, longitude=78.01, estimated_cost_inr=500, place_id=pid))
        db.commit()
    return tid, ids


def act(aid):
    with database.SessionLocal() as db:
        a = db.query(MI.ItineraryActivityModel).filter_by(id=aid).first()
        return {c.name: getattr(a, c.name) for c in MI.ItineraryActivityModel.__table__.columns}


def options(headers, tid, aid):
    return client.post("/api/trips/itinerary/swap-options", headers=headers, json={
        "trip_id": tid, "destination": "Agra", "activity_title": "x", "activity_id": aid})


a, b = new_user("sw_a"), new_user("sw_b")
tid, ids = seed("sw_a")

# ---------------------------------------------------------------- swap-options
r = options(a, tid, ids["walk"])
alts = r.json().get("alternatives") or []
names = [x["title"] for x in alts]
check("Friday 10 AM: 3 open sights; Taj (closed Fri) and Agra Fort (in the trip) never shown",
      r.status_code == 200 and set(names) == {"Itimad-ud-Daulah", "Akbar's Tomb", "Mehtab Bagh"}, (r.status_code, names))
check("model down: the best rated are returned, real Google places with hours",
      names[2] == "Mehtab Bagh" and all(x["placeId"] and x["hours"] == "09:00-17:00" and x["latitude"] for x in alts), alts)

r = options(a, tid, ids["dinner"])
check("8 PM dinner: open restaurants only", {x["title"] for x in r.json()["alternatives"]} == {"Pinch of Spice", "Peshawri"},
      r.json())

real_complete_json = ai_provider.complete_json
ai_provider.complete_json = lambda *a_, **k: json.dumps({"picks": [
    {"ref": FX.ref("pid_mehtab_000"), "tag": "Garden", "cost": 300, "description": "Taj view from across the river."},
    {"ref": "Pbogus00", "tag": "x"}, {"ref": FX.ref("pid_taj_000000"), "tag": "closed"}]})
r = options(a, tid, ids["walk"])
alts = r.json()["alternatives"]
check("the model only picks from the open list: its pick first, made-up / closed refs ignored, the rest filled",
      [x["title"] for x in alts][0] == "Mehtab Bagh" and alts[0]["cost"] == 300 and len(alts) == 3
      and "Taj Mahal" not in [x["title"] for x in alts], [x["title"] for x in alts])
ai_provider.complete_json = real_complete_json

r = options(a, tid, ids["cruise"])
check("Saturday 6 PM: nothing open -> empty state", r.status_code == 200 and r.json()["alternatives"] == []
      and r.json()["empty"] is True and "Nothing else is open" in r.json()["message"], r.json())
check("another user's activity -> 404", options(b, tid, ids["walk"]).status_code == 404)
check("signed out -> 401", client.post("/api/trips/itinerary/swap-options", json={
    "trip_id": tid, "destination": "Agra", "activity_title": "x", "activity_id": ids["walk"]}).status_code == 401)

# ---------------------------------------------------------------- swap-execute (the swap modal)
before = act(ids["walk"])
r = client.post("/api/trips/itinerary/swap-execute", headers=a, json={
    "trip_id": tid, "day_number": 2, "old_activity_id": ids["walk"],
    "new_activity": {"title": "Taj Mahal", "location": "Taj Mahal", "cost": 1300, "placeId": "pid_taj_000000"}})
check("swap-execute into the Taj on a Friday -> 409 PLACE_CLOSED with the hours", r.status_code == 409
      and r.json()["error_code"] == "PLACE_CLOSED" and "closed" in r.json()["detail"], r.json())
check("... nothing changed", act(ids["walk"]) == before)

r = client.post("/api/trips/itinerary/swap-execute", headers=a, json={
    "trip_id": tid, "day_number": 1, "old_activity_id": ids["walk"],          # wrong day number: the activity's own day is used
    "new_activity": {"title": "Itimad-ud-Daulah", "location": "Itimad-ud-Daulah", "cost": 310, "placeId": "pid_itimad_000",
                     "latitude": 1.0, "longitude": 1.0}})
w = act(ids["walk"])
check("swap-execute into an open place -> saved with Google's place and coordinates, slot kept",
      r.status_code == 200 and w["title"] == "Itimad-ud-Daulah" and w["place_id"] == "pid_itimad_000"
      and w["latitude"] == 27.1929 and w["hours_status"] == "open" and w["verify_status"] == "verified"
      and w["time_slot"] == "10:00 AM" and w["activity_type"] == "SIGHTSEEING", (r.status_code, w))
r = client.post("/api/trips/itinerary/swap-execute", headers=b, json={
    "trip_id": tid, "old_activity_id": ids["dinner"], "new_activity": {"title": "Peshawri"}})
check("swap-execute on another user's trip -> 404", r.status_code == 404, r.status_code)

# ---------------------------------------------------------------- concierge swap / PATCH mutation
r = client.post("/api/trips/itinerary/swap", headers=a, json={
    "trip_id": tid, "activity_id": ids["cruise"], "replacement": {"name": "Mehtab Bagh", "estimatedCost": 300}})
check("mutation: Mehtab Bagh at 6 PM (closes 17:00) -> 409", r.status_code == 409 and r.json()["error_code"] == "PLACE_CLOSED",
      r.json())
r = client.post("/api/trips/itinerary/swap", headers=a, json={
    "trip_id": tid, "activity_id": ids["cruise"],
    "replacement": {"name": "Mehtab Bagh", "estimatedCost": 300, "timeSlot": "02:00 PM"}})
c = act(ids["cruise"])
check("mutation with an explicit open slot -> saved at that slot, open", r.status_code == 200 and c["time_slot"] == "02:00 PM"
      and c["place_id"] == "pid_mehtab_000" and c["hours_status"] == "open"
      and r.json()["updatedActivity"]["hoursStatus"] == "open", (r.status_code, c["time_slot"], c["place_id"]))
r = client.patch(f"/api/trips/{tid}/itinerary/activities/{ids['dinner']}", headers=a, json={
    "replacement": {"name": "Peshawri", "estimatedCost": 2500}})
d = act(ids["dinner"])
check("PATCH replacement into an open restaurant at 8 PM -> saved", r.status_code == 200 and d["place_id"] == "pid_peshawri_0"
      and d["time_slot"] == "08:00 PM", (r.status_code, d["place_id"]))

search.down = True
FX.OP.STORE = FX.MemStore()                                    # nothing cached: Google must be asked
r = client.post("/api/trips/itinerary/swap", headers=a, json={
    "trip_id": tid, "activity_id": ids["fort"], "replacement": {"name": "Akbar's Tomb"}})
check("Google unreachable -> 503, nothing changed", r.status_code == 503 and r.json()["error_code"] == "HOURS_UNAVAILABLE"
      and act(ids["fort"])["title"] == "Agra Fort", r.json())
r = client.post("/api/trips/itinerary/swap", headers=a, json={
    "trip_id": tid, "activity_id": ids["fort"], "replacement": {"isConfirmed": True}})
check("a swap that keeps the place (confirm only) needs no hours check", r.status_code == 200 and act(ids["fort"])["is_confirmed"],
      r.status_code)
search.down = False

# ---------------------------------------------------------------- WS trips:swap_activity (one connection)
with client.websocket_connect("/ws") as ws:
    ws.send_json({"id": "1", "action": "trips:swap_activity", "payload": {
        "trip_id": tid, "activity_id": ids["walk"], "replacement": {"name": "Taj Mahal", "placeId": "pid_taj_000000"},
        "token": "sw_a"}})
    closed_reply = ws.receive_json()
    ws.send_json({"id": "2", "action": "trips:swap_activity", "payload": {
        "trip_id": tid, "activity_id": ids["fort"], "replacement": {"name": "Akbar's Tomb"}, "token": "sw_a"}})
    ok_reply = ws.receive_json()
check("WS swap into the Taj on a Friday -> 409 PLACE_CLOSED, nothing changed", closed_reply.get("status") == 409
      and closed_reply.get("error_code") == "PLACE_CLOSED" and act(ids["walk"])["title"] == "Itimad-ud-Daulah", closed_reply)
f = act(ids["fort"])
check("WS swap into an open place -> saved with Google's place, slot kept", ok_reply.get("status") in (200, None)
      and f["place_id"] == "pid_akbar_0000" and f["hours_status"] == "open" and f["time_slot"] == "10:00 AM",
      (ok_reply, f["place_id"]))

# ---------------------------------------------------------------- concierge suggestions
r = client.post("/api/ai/concierge", headers=a, json={"message": "swap this", "intent": "SWAP_ACTIVITY", "tripId": tid,
                                                       "activityId": ids["dinner"]})
recs = r.json().get("recommendations") or []
check("concierge swap: only open restaurants not in the trip, at the activity's own slot",
      r.status_code == 200 and [x["name"] for x in recs] == ["Pinch of Spice"] and recs[0]["startTime"] == "08:00 PM"
      and recs[0]["placeId"] == "pid_pinch_0000", (r.status_code, recs))
r = client.post("/api/ai/concierge", headers=b, json={"message": "swap this", "intent": "SWAP_ACTIVITY", "tripId": tid,
                                                       "activityId": ids["dinner"]})
check("concierge swap on another user's activity: nothing shown", r.status_code == 200
      and r.json().get("recommendations") == [], r.json())

finish()
