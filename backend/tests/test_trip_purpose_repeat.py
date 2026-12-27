"""
Work / event trips: place_verify and the generic blocks (planSlot EVENT / WORK / STAY) that repeat across days
(feat/trip-purpose). Fake Google, no real calls.
  1. No Google look-up for the EVENT / WORK / STAY blocks; no verify_status on EVENT / WORK lines; WORK lines get the
     stay hotel (no place id); real venues are still checked.
  2. No hotel found: WORK lines have no hotel, no coordinates and no status.
Run from backend/: python -m tests.test_trip_purpose_repeat
"""
import io
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
os.environ["OPENAI_API_KEY"] = "test-key-not-real"

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import database  # noqa: E402

database.engine = create_engine(f"sqlite:///{os.path.join(SCRATCH, 'repeat.db')}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)
import models_db, models_trip, models_itinerary, models_package, models_place  # noqa: E401,E402,F401
database.Base.metadata.create_all(bind=database.engine)

import place_verify as PV  # noqa: E402
import place_lookup as PCI  # noqa: E402
import place_lookup as PP  # noqa: E402
from schemas_itinerary import GeneratedItinerarySchema  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail != "" and not cond) else ""), flush=True)


BASE = (12.845, 77.66)
EC = {"id": "ChIJec", "name": "Electronic City", "city": "Bengaluru", "region": "Karnataka",
      "latitude": BASE[0], "longitude": BASE[1]}
DEST = {"name": "Bengaluru", "city": "Bengaluru", "country": "India", "latitude": 12.97, "longitude": 77.59}


def a(title, loc, kind="DINING", time="09:00 AM", slot=None, lat=None, lng=None):
    out = {"timeSlot": time, "title": title, "description": "x", "activityType": kind, "locationName": loc,
           "latitude": lat, "longitude": lng, "estimatedCostInr": 0}
    if slot:
        out["planSlot"] = slot
    return out


def day(n, acts):
    return {"dayNumber": n, "date": f"2026-12-{11 + n}", "title": f"Day {n}", "summary": "s", "activities": acts}


# The 2-day evidence: the event block and the hotel-room work block on both days, same title, same place, and
# (as models do) the base area's coordinates on every generic block.
def generic_plan(marked=True, meal2="Udupi Upahar, Electronic City Phase 1"):
    s = (lambda v: v) if marked else (lambda v: None)
    return {"title": "Plan", "days": [
        day(1, [a("Airport to Electronic City", "Kempegowda International Airport", kind="TRANSIT", time="07:00 AM"),
                a("Check in: Hotel near Electronic City", "Hotel near Electronic City", kind="RELAXATION",
                  time="08:30 AM", slot=s("STAY"), lat=BASE[0], lng=BASE[1]),
                a("Your event, in the Electronic City area", "Electronic City area", kind="SIGHTSEEING",
                  time="10:00 AM", slot=s("EVENT"), lat=BASE[0], lng=BASE[1]),
                a("Lunch at Neo Food Court", "Neo Food Court, Electronic City Phase 1", time="01:30 PM"),
                a("Work Session - Hotel Room", "Hotel near Electronic City", kind="RELAXATION", time="06:00 PM",
                  slot=s("WORK"), lat=BASE[0], lng=BASE[1])]),
        day(2, [a("Stay: Hotel near Electronic City", "Hotel near Electronic City", kind="RELAXATION",
                  time="08:00 AM", slot=s("STAY"), lat=BASE[0], lng=BASE[1]),
                a("Your event, in the Electronic City area", "Electronic City area", kind="SIGHTSEEING",
                  time="10:00 AM", slot=s("EVENT"), lat=BASE[0], lng=BASE[1]),
                a(f"Lunch at {meal2.split(',')[0]}", meal2, time="01:30 PM"),
                a("Work Session - Hotel Room", "Hotel near Electronic City", kind="RELAXATION", time="04:00 PM",
                  slot=s("WORK"), lat=BASE[0], lng=BASE[1]),
                a("Electronic City to the airport", "Kempegowda International Airport", kind="TRANSIT", time="07:00 PM")]),
    ], "transportSuggestions": []}


VENUE_QUERIES = []
HOTEL_CALLS = []
VENUES = {"neo food court, electronic city phase 1": ("Neo Food Court", 12.846, 77.661),
          "udupi upahar, electronic city phase 1": ("Udupi Upahar Electronic City Phase 1", 12.847, 77.662)}
LEMON = {"id": "ChIJ_lemon", "place_id": "ChIJ_lemon", "name": "Lemon Tree Hotel, Electronic City",
         "latitude": BASE[0] + 0.008, "longitude": BASE[1], "display_name": "Lemon Tree Hotel, Hosur Road, Bengaluru",
         "types": ["lodging", "hotel"], "rating": 4.3, "user_rating_count": 5400}


def fake_venue_search(query):
    VENUE_QUERIES.append(query)
    key = query[: -len(" Bengaluru")].lower() if query.endswith(" Bengaluru") else query.lower()
    hit = VENUES.get(key)
    rs = [{"place_id": f"ChIJ_{hit[0].replace(' ', '')}", "name": hit[0], "latitude": hit[1], "longitude": hit[2]}] if hit else []
    return SimpleNamespace(results=rs, unavailable=False, ambiguous=False)


def fake_hotels(query, lat, lng, radius_m):
    HOTEL_CALLS.append(query)
    return [LEMON]


print("\n== 1. place verify skips the generic blocks")
s = GeneratedItinerarySchema.model_validate(generic_plan())
trip = SimpleNamespace(id="t", title="Bengaluru", destination=DEST, purpose_type="event", purpose_text="hackathon", base_area=EC)
with mock.patch.object(PCI, "_default_search", fake_venue_search), mock.patch.object(PP, "_google_hotels", fake_hotels), \
        redirect_stdout(io.StringIO()):
    out = PV.verify_itinerary(s, trip)
check("no Google venue look-up for the event, the hotel-room sessions or the stay lines",
      not any("electronic city area" in q.lower() or "hotel" in q.lower() for q in VENUE_QUERIES)
      and len(VENUE_QUERIES) == 2, VENUE_QUERIES)
check("ONE hotel search for the whole trip", HOTEL_CALLS == ["hotel near Electronic City, Bengaluru"], HOTEL_CALLS)
check("event lines: no verify_status, no place id", (0, 2) not in out and (1, 1) not in out, sorted(out))
work = [out[(0, 4)], out[(1, 3)]]
check("work lines: no verify_status, no place id, the stay hotel as their place", all(
    x["status"] is None and x["place_id"] is None and x["stay"]["name"] == "Lemon Tree Hotel, Electronic City"
    and x["stay"]["latitude"] == LEMON["latitude"] for x in work), work)
check("stay lines: the real hotel, verified", all(
    out[p]["stay"]["name"] == "Lemon Tree Hotel, Electronic City" and out[p]["status"] == "verified" for p in ((0, 1), (1, 0))))
check("real venues still checked: the two meals verified", [(out[p]["status"], out[p]["place_id"]) for p in ((0, 3), (1, 2))]
      == [("verified", "ChIJ_NeoFoodCourt"), ("verified", "ChIJ_UdupiUpaharElectronicCityPhase1")], out)
check("no 'not_found' anywhere", not any(x["status"] == "not_found" for x in out.values()))

print("\n== 2. no hotel found: still no label")
s = GeneratedItinerarySchema.model_validate(generic_plan())
trip = SimpleNamespace(id="t", title="Bengaluru", destination=DEST, purpose_type="event", purpose_text="hackathon", base_area=EC)
with redirect_stdout(io.StringIO()):
    out = PV.verify_itinerary(s, trip, fake_venue_search, hotel_search_fn=lambda *x: [])
check("work line without a hotel: no hotel, no coordinates, no status",
      out[(0, 4)] == {"status": None, "place_id": None, "latitude": None, "longitude": None, "stay": None}, out.get((0, 4)))
check("event positions get no record at all", (0, 2) not in out and (1, 1) not in out, sorted(out))

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
