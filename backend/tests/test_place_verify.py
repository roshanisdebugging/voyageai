"""
Place verification checks (backend/place_verify.py). Google is always simulated (a fake search_fn); the app DB is
a throwaway SQLite file; the plan is a fixed Kochi itinerary. Run from backend/: python -m tests.test_place_verify

all found; some not found; a ~140 km outlier flagged "far" (the Kairali / Palakkad case); a day with fewer than 2
found stops skips the check; TRANSIT and generic items skipped; the 20-call cap; quota error / exception / time
limit leave the activities unverified; only place_id + coordinates kept; a plan with no placeId is looked up through
the default search; the API returns the optional fields and an old row still serialises.
"""
import io
import json
import os
import sys
import tempfile
import threading
import time
import uuid
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
os.environ["VOICE_TTS_ENABLED"] = "false"
os.environ.pop("VOICE_DEBUG_STORE", None)

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_verify_")

from sqlalchemy import create_engine, inspect  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'verify.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import main  # noqa: E402
from routers import ws_app  # noqa: E402
import place_verify as PV  # noqa: E402
import place_lookup as PCI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from redis_client import redis_conn  # noqa: E402
from schemas_itinerary import GeneratedItinerarySchema  # noqa: E402
from services.google_maps_service import GoogleQuotaError  # noqa: E402
from trip_lifecycle import today_ist  # noqa: E402

ws_app.SessionLocal = database.SessionLocal
database.Base.metadata.create_all(bind=database.engine)
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


KOCHI = (9.9312, 76.2673)
START = (today_ist() + timedelta(days=20)).isoformat()


def act(time_slot, title, loc, lat=9.95, lng=76.26, kind="SIGHTSEEING", cost=500):
    return {"timeSlot": time_slot, "title": title, "description": f"About {title}", "activityType": kind,
            "locationName": loc, "latitude": lat, "longitude": lng, "estimatedCostInr": cost}


# Day 1: three Kochi stops. Day 2: Fort Kochi + the Kairali spa (~140 km away in the fake Google) + airport departure.
# Day 3: one found stop and one Google doesn't know (fewer than 2 found: no distance check).
PLAN = {"title": "Kochi", "days": [
    {"dayNumber": 1, "date": START, "title": "Kochi", "summary": "s", "activities": [
        act("09:00 AM", "Fort Kochi walk", "Fort Kochi Beach", 9.9658, 76.2421),
        act("12:00 PM", "Lunch at Kashi Art Cafe", "Kashi Art Cafe", 9.9667, 76.2425, "DINING", 800),
        act("04:00 PM", "Mattancherry Palace", "Mattancherry Palace", 9.9580, 76.2595),
    ]},
    {"dayNumber": 2, "date": START, "title": "Spa day", "summary": "s", "activities": [
        act("09:00 AM", "Chinese fishing nets", "Chinese Fishing Nets", 9.9680, 76.2420),
        act("01:00 PM", "Ayurvedic spa in Kochi", "Kairali Ayurvedic Healing Village, Palakkad Road", 9.98, 76.30, "RELAXATION", 4000),
        act("03:00 PM", "Jew Town shopping", "Jew Town", 9.9576, 76.2597),
        act("07:00 PM", "Departure", "Cochin International Airport", 10.152, 76.401, "TRANSIT", 0),
    ]},
    {"dayNumber": 3, "date": START, "title": "Last day", "summary": "s", "activities": [
        act("10:00 AM", "Marine Drive walk", "Marine Drive", 9.9779, 76.2760),
        act("02:00 PM", "Imaginary Museum", "Zzyzx Imaginary Museum", 9.99, 76.28),
    ]},
]}

# What the fake Google knows: venue -> (name Google returns, lat, lng). Kairali ~140 km from Kochi.
GOOGLE = {
    "fort kochi beach": ("Fort Kochi Beach", 9.9650, 76.2410),
    "kashi art cafe": ("Kashi Art Cafe", 9.9665, 76.2428),
    "mattancherry palace": ("Mattancherry Palace Museum", 9.9585, 76.2590),
    "chinese fishing nets": ("Chinese Fishing Nets", 9.9683, 76.2418),
    "kairali ayurvedic healing village, palakkad road": ("Kairali - The Ayurvedic Healing Village", 11.02, 76.93),
    "jew town": ("Jew Town", 9.9575, 76.2600),
    "marine drive": ("Marine Drive", 9.9780, 76.2765),
}


class FakeGoogle:
    def __init__(self, fail_after=None, error=None, delay=0.0):
        self.queries, self.fail_after, self.error, self.delay = [], fail_after, error, delay
        self._lock = threading.Lock()

    def __call__(self, query):
        with self._lock:
            self.queries.append(query)
            n = len(self.queries)
        if self.delay:
            time.sleep(self.delay)
        if self.error is not None and (self.fail_after is None or n > self.fail_after):
            raise self.error
        venue = query[: -len(" Kochi")].lower() if query.endswith(" Kochi") else query.lower()
        hit = GOOGLE.get(venue)
        if hit is None and venue.startswith("venue "):
            hit = (venue.title(), KOCHI[0] + 0.001 * int(venue.split()[1]), KOCHI[1])
        if hit is None:
            return SimpleNamespace(results=[], unavailable=False, ambiguous=False)
        name, lat, lng = hit
        return SimpleNamespace(results=[{"place_id": f"ChIJ_{abs(hash(name)) % 10**8}", "name": name, "latitude": lat,
                                         "longitude": lng, "rating": 4.9, "photos": ["p1"], "address": "GOOGLE ADDRESS"}],
                               unavailable=False, ambiguous=False)


TRIP = SimpleNamespace(id="trip_unit", title="Kochi", destination={"name": "Kochi", "latitude": KOCHI[0], "longitude": KOCHI[1]})


def schema(plan=PLAN):
    return GeneratedItinerarySchema.model_validate(json.loads(json.dumps(plan)))


def run(plan=PLAN, google=None, **kw):
    buf = io.StringIO()
    s = schema(plan)
    with redirect_stdout(buf):
        out = PV.verify_itinerary(s, TRIP, google or FakeGoogle(), **kw)
    return s, out, buf.getvalue()


# ---------------- unit: statuses
g = FakeGoogle()
s, out, log = run(google=g)
st = {(d, a): r["status"] for (d, a), r in out.items()}
check("all known venues found; the Kairali stop ~140 km away -> 'far'", st == {
    (0, 0): "verified", (0, 1): "verified", (0, 2): "verified", (1, 0): "verified", (1, 1): "far", (1, 2): "verified",
    (2, 0): "verified", (2, 1): "not_found"}, st)
check("TRANSIT (airport departure) skipped: never looked up, no status", (1, 3) not in out
      and not any("Airport" in q for q in g.queries), g.queries)
check("day 3: one found + one not found -> fewer than 2 found, no distance check", st[(2, 0)] == "verified")
check("the query is locationName + the destination", "Kashi Art Cafe Kochi" in g.queries and len(g.queries) == 8, g.queries)
r = out[(0, 0)]
check("found: Google's place_id and coordinates; nothing else kept", set(r) == {"status", "place_id", "latitude", "longitude"}
      and r["place_id"].startswith("ChIJ_") and (r["latitude"], r["longitude"]) == (9.9650, 76.2410), r)
check("not found: no place_id, no coordinates", out[(2, 1)] == {"status": "not_found", "place_id": None, "latitude": None, "longitude": None})
check("the schema itself is not changed (the itinerary cache keeps the model's plan)",
      s.days[0].activities[0].latitude == 9.9658 and s.days[1].activities[1].locationName.startswith("Kairali"))
check("log: one line, counts only", log.strip().count("\n") == 0 and log.startswith("[PLACE VERIFY] trip=trip_unit activities=9 verified=6 not_found=1 far=1 google_calls=8 ms=")
      and "Kairali" not in log and "Kochi" not in log, log)

# all found / some not found
plan_ok = json.loads(json.dumps(PLAN))
plan_ok["days"] = plan_ok["days"][:1]
_, out_ok, _ = run(plan_ok)
check("all found -> all verified", sorted(r["status"] for r in out_ok.values()) == ["verified"] * 3)
plan_some = json.loads(json.dumps(PLAN))
plan_some["days"][0]["activities"][2]["locationName"] = "Nowhere Hall"
_, out_some, _ = run(plan_some)
check("some not found -> those not_found, the rest verified", out_some[(0, 2)]["status"] == "not_found"
      and out_some[(0, 0)]["status"] == out_some[(0, 1)]["status"] == "verified")
plan_two = {"title": "x", "days": [{"dayNumber": 1, "date": START, "title": "d", "summary": "s", "activities": [
    act("09:00 AM", "Spa", "Kairali Ayurvedic Healing Village, Palakkad Road"), act("11:00 AM", "Museum", "Zzyzx Imaginary Museum")]}]}
_, out_two, _ = run(plan_two)
check("a day with 1 found stop far away: no distance check (stays verified)", out_two[(0, 0)]["status"] == "verified"
      and out_two[(0, 1)]["status"] == "not_found")

# generic items
for title, loc, kind, looked in (("Departure", "Kochi Airport", "SIGHTSEEING", False), ("Free time", "Free time", "RELAXATION", False),
                                 ("Check-in at hotel", "Hotel", "RELAXATION", False), ("Check-in", "Taj Malabar Resort", "RELAXATION", True)):
    a_ = SimpleNamespace(activityType=kind, locationName=loc, title=title)
    check(f"generic: {title!r} / {loc!r} -> {'looked up' if looked else 'skipped'}", (PV.venue_of(a_, "Kochi") is not None) == looked)

# the 20-call cap
many = {"title": "x", "days": [{"dayNumber": 1, "date": START, "title": "d", "summary": "s", "activities": [
    act(f"{8 + i // 4:02d}:{(i % 4) * 15:02d} AM" if 8 + i // 4 < 12 else f"{8 + i // 4 - 12 or 12:02d}:{(i % 4) * 15:02d} PM",
        f"Stop {i}", f"Venue {i}", 9.9 + i / 1000, 76.2) for i in range(30)]}]}
gc = FakeGoogle()
_, out_c, log_c = run(many, gc)
check("cap: at most 20 Google calls per trip; the rest stay unverified", len(gc.queries) == 20 and len(out_c) == 20
      and "google_calls=20" in log_c and "stopped=cap" in log_c, (len(gc.queries), len(out_c)))
trip_nocoords = SimpleNamespace(id="t", title="Kochi", destination={"name": "Kochi"})
gn = FakeGoogle()
with redirect_stdout(io.StringIO()):
    PV.verify_itinerary(schema(many), trip_nocoords, gn)
check("cap: the destination look-up (no coordinates) counts too", len(gn.queries) == 20, len(gn.queries))

# quota / exception / time limit
gq = FakeGoogle(fail_after=0, error=GoogleQuotaError("quota"))
_, out_q, log_q = run(google=gq)
check("quota error -> nothing verified, nothing stored, logged", out_q == {} and "stopped=error:GoogleQuotaError" in log_q, log_q)
gq2 = FakeGoogle(fail_after=2, error=GoogleQuotaError("quota"))
_, out_q2, _ = run(many, gq2)
check("quota error after 2 calls -> the remaining stay unverified (no not_found for them)", len(out_q2) <= 4 + 2
      and all(r["status"] == "verified" for r in out_q2.values()) and len(gq2.queries) < 12, (len(out_q2), len(gq2.queries)))
_, out_u, log_u = run(google=lambda q: SimpleNamespace(results=[], unavailable=True, ambiguous=False))
check("paused / unavailable -> unverified", out_u == {} and "stopped=unavailable" in log_u, log_u)
_, out_e, log_e = run(google=FakeGoogle(error=RuntimeError("boom")))
check("an exception in a look-up -> unverified", out_e == {} and "stopped=error:RuntimeError" in log_e and "boom" not in log_e, log_e)
with mock.patch.object(PCI, "_km", side_effect=ValueError("x")):
    _, out_k, log_k = run()
check("an exception in the step itself -> everything unverified (nothing half-done)", out_k == {} and "stopped=error:ValueError" in log_k, log_k)
t0 = time.perf_counter()
_, out_t, log_t = run(google=FakeGoogle(delay=1.0), time_limit_s=0.3)
took = time.perf_counter() - t0
check("time limit: the step returns on time and the slow look-ups stay unverified", took < 0.9 and out_t == {}
      and "stopped=time_limit" in log_t, (round(took, 2), log_t))

# ---------------- no placeId on any activity, no search passed in: place_verify does its own look-ups
g = FakeGoogle()
s = schema()
check("nothing in the plan carries a placeId", all(a.placeId is None for d in s.days for a in d.activities))
with mock.patch.object(PCI, "_default_search", g), redirect_stdout(io.StringIO()):
    out_d = PV.verify_itinerary(s, TRIP)
check("no placeId: every named venue is looked up through the default Google search, same statuses",
      len(g.queries) == 8 and {k: r["status"] for k, r in out_d.items()} == st, (len(g.queries), out_d))

# ---------------- the API (SQLite): a saved plan with the checked fields
NOW = datetime.now(timezone.utc).isoformat()
client = TestClient(main.app)
client.__enter__()
reg = client.post("/api/auth/register", json={"name": "Verify T", "email": f"pv_{uuid.uuid4().hex[:6]}@example.com", "password": "secret123"})
TOKEN, UID = reg.json()["token"], reg.json()["user"]["id"]
client.cookies.clear()
H = {"Authorization": f"Bearer {TOKEN}"}


def make_trip(days=3, snap=None):
    tid = f"trip_pv_{uuid.uuid4().hex[:8]}"
    end = (datetime.fromisoformat(START) + timedelta(days=days - 1)).date().isoformat()
    with database.SessionLocal() as db:
        db.add(TripModel(id=tid, user_id=UID, title="Kochi", status="PLANNING", start_date=START, end_date=end, total_days=days,
                         destination={"name": "Kochi", "latitude": KOCHI[0], "longitude": KOCHI[1]},
                         travelers=[{"type": "ADULT"}], budget={"targetAmount": 50000}, preferences_snapshot=snap or {},
                         created_at=NOW, updated_at=NOW, itinerary_status="GENERATING"))
        db.commit()
    return tid


def save_plan(tid):
    """PLAN saved with what place_verify returned for it (the itinerary job used to do this)."""
    _, checked, _ = run()
    with database.SessionLocal() as db:
        db.add(ItineraryModel(id=f"itin_{tid}", trip_id=tid, version=1, status="READY", provider_name="TEST", created_at=NOW, updated_at=NOW))
        for di, d in enumerate(PLAN["days"]):
            db.add(ItineraryDayModel(id=f"day_{tid}_{di}", itinerary_id=f"itin_{tid}", day_number=d["dayNumber"], date=d["date"], title=d["title"], summary=d["summary"]))
            db.flush()
            for ai, a in enumerate(d["activities"]):
                rec = checked.get((di, ai)) or {}
                db.add(ItineraryActivityModel(id=f"act_{tid}_{di}_{ai}", day_id=f"day_{tid}_{di}", time_slot=a["timeSlot"], title=a["title"],
                                              description=a["description"], activity_type=a["activityType"], location_name=a["locationName"],
                                              latitude=rec.get("latitude") or a["latitude"], longitude=rec.get("longitude") or a["longitude"],
                                              estimated_cost_inr=a["estimatedCostInr"], place_id=rec.get("place_id"), verify_status=rec.get("status")))
        db.query(TripModel).filter(TripModel.id == tid).update({"itinerary_status": "READY"})
        db.commit()


T1 = make_trip()
save_plan(T1)
cols = {c["name"] for c in inspect(database.engine).get_columns("itinerary_activities")}
check("model: only place_id and verify_status added for this (no rating / photo / name columns)",
      {"place_id", "verify_status"} <= cols and not any(w in c for c in cols for w in ("rating", "photo", "google")), sorted(cols))
# a MOCK itinerary (AI_PROVIDER=mock) is never sent to Google
check("mock AI output is never verified", PV.should_verify("MOCK") is False and PV.should_verify("OPENAI") and PV.should_verify("CACHED"))

# ---------------- API: optional fields; an old row (NULL) still serialises
g1 = client.get(f"/api/trips/{T1}/itinerary", headers=H)
acts = [a for d in g1.json().get("days", []) for a in d["activities"]]
kai = next(a for a in acts if a["locationName"].startswith("Kairali"))
check("API: placeId + verifyStatus on each activity", g1.status_code == 200 and kai["verifyStatus"] == "far" and kai["placeId"].startswith("ChIJ_")
      and all("verifyStatus" in a and "placeId" in a for a in acts), g1.status_code)
with database.SessionLocal() as db:
    db.query(ItineraryActivityModel).update({ItineraryActivityModel.place_id: None, ItineraryActivityModel.verify_status: None},
                                            synchronize_session=False)
    db.commit()
for path in (f"/api/trips/{T1}/itinerary", f"/api/trips/{T1}"):
    gr = client.get(path, headers=H)
    check(f"API: an old row (NULL fields) still serialises ({path})", gr.status_code == 200, gr.status_code)
olds = [a for d in client.get(f"/api/trips/{T1}/itinerary", headers=H).json()["days"] for a in d["activities"]]
check("API: NULL -> verifyStatus null (no label)", all(a["verifyStatus"] is None and a["placeId"] is None for a in olds))

client.__exit__(None, None, None)
print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
