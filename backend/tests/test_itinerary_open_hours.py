"""Generation with the opening-hours pool (PLAN.md "Trip AI: open places first"): the prompt lists the places with
their hours per trip day, a plan that breaks rule 12 gets one correction, enforce_open drops what is still closed,
the trip is counted when READY, and a failure leaves nothing stale (new trip deleted, regenerate keeps its plan).
Google and the AI are faked; SQLite. Run from backend/: python -m tests.test_itinerary_open_hours"""
import json
import os
from datetime import timedelta

from tests.fake_billing_setup import check as _check, client, database, finish, new_user

import ai_provider
import itinerary_service as svc
import plan_card_itinerary as PCI
import trip_lifecycle
from billing import limits
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel
from models_trip import TripModel
from tests import open_places_fixtures as FX


def check(name, cond, detail=""):
    _check(name + (f"  [{detail}]" if detail != "" and not cond else ""), cond)


os.environ["LIMITS_ENABLED"] = "true"
os.environ.pop("DEMO_MODE", None)
search = FX.install()
trip_lifecycle.enqueue_itinerary_generation = lambda trip_id: True
ai_provider.ai_provider_name = lambda: "openai"
cache_keys = []
svc.get_cached_itinerary = lambda key: None
svc.set_cached_itinerary = lambda key, plan: cache_keys.append(key)


def no_google(query):
    raise AssertionError("place_verify must not look up places that came from the pool")


PCI._default_search = no_google

import main  # noqa: E402


async def _no_limit():
    return True


for limiter in (main.ai_trip_limiter, main.places_limiter, main.general_limiter):
    main.app.dependency_overrides[limiter] = _no_limit

TAJ, FORT, ITIMAD, MEHTAB = FX.ref("pid_taj_000000"), FX.ref("pid_fort_00000"), FX.ref("pid_itimad_000"), FX.ref("pid_mehtab_000")
PINCH, PESH = FX.ref("pid_pinch_0000"), FX.ref("pid_peshawri_0")
START = FX.thursday_start()                       # Day 1 Thu, Day 2 Fri (Taj closed), Day 3 Sat


def act(time, title, ref=None, kind="SIGHTSEEING", loc=None, cost=0, lat=27.17, lng=78.03):
    a = {"timeSlot": time, "title": title, "description": "x", "activityType": kind, "locationName": loc or title,
         "latitude": lat, "longitude": lng, "estimatedCostInr": cost}
    if ref:
        a["placeRef"] = ref
    return a


def plan(day2):
    return {"title": "Agra", "days": [
        {"dayNumber": 1, "date": "x", "title": "Forts", "summary": "s",
         "activities": [act("09:00 AM", "Agra Fort", FORT, lat=27.1795), act("08:00 PM", "Dinner at Pinch of Spice", PINCH, "DINING", "Pinch of Spice", 1200, lat=27.1601)]},
        {"dayNumber": 2, "date": "x", "title": "Day 2", "summary": "s", "activities": day2},
        {"dayNumber": 3, "date": "x", "title": "Taj", "summary": "s",
         "activities": [act("07:00 AM", "Taj Mahal sunrise", TAJ, cost=2500, lat=27.1751), act("08:00 PM", "Dinner at Peshawri", PESH, "DINING", "Peshawri", 4000, lat=27.162)]}]}


GOOD_DAY2 = [act("10:00 AM", "Itimad-ud-Daulah", ITIMAD, lat=27.1929), act("03:00 PM", "Mehtab Bagh sunset", MEHTAB, lat=27.1797)]
BAD_DAY2 = [act("09:00 AM", "Taj Mahal", TAJ, lat=27.1751),                                   # closed on Friday
            act("04:00 PM", "Mehtab Bagh sunset", MEHTAB, lat=27.1797)]
seen = {"prompts": []}


def chain(first, second=None, fail=None):
    """Stands in for ai_provider.generate_itinerary: one answer, one correction, then give up (like the real one)."""
    def fake(prompt, validate, correction_prompt):
        seen["prompts"] = [prompt]
        if fail:
            raise ai_provider.ItineraryGenerationError(f"AI_GENERATION_ERROR: itinerary generation failed ({fail})")
        parsed, why = validate(json.dumps(first))
        if parsed is not None:
            return parsed, "OPENAI"
        seen["prompts"].append(correction_prompt(why))
        parsed, why = validate(json.dumps(second if second is not None else first))
        if parsed is not None:
            return parsed, "OPENAI"
        raise ai_provider.ItineraryGenerationError("AI_GENERATION_ERROR: itinerary generation failed "
                                                   f"(OPENAI: invalid output ({why[:60]}))")
    return fake


def new_trip(user):
    body = {"destination": FX.AGRA, "startDate": START.isoformat(), "endDate": (START + timedelta(days=2)).isoformat(),
            "tripStyle": ["CULTURE"]}
    r = client.post("/api/trips", json=body, headers=user)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def saved(trip_id):
    with database.SessionLocal() as db:
        itin = db.query(ItineraryModel).filter_by(trip_id=trip_id).first()
        if not itin:
            return []
        out = []
        for d in db.query(ItineraryDayModel).filter_by(itinerary_id=itin.id).order_by(ItineraryDayModel.day_number).all():
            for a in db.query(ItineraryActivityModel).filter_by(day_id=d.id).all():
                out.append((d.day_number, a.title, a.place_id, a.hours_status, a.verify_status, a.latitude, a.time_slot))
        return out


def used(user_id):
    with database.SessionLocal() as db:
        return limits.usage_summary(db, user_id)["trips"].used


def trip_row(trip_id):
    with database.SessionLocal() as db:
        return db.query(TripModel).filter_by(id=trip_id).first()


# ---------------------------------------------------------------- A: first answer breaks rule 12 -> correction -> READY
u = new_user("gen_a")
tid = new_trip(u)
calls_at_submit = len(search.calls)
ai_provider.generate_itinerary = chain(plan(BAD_DAY2), plan(GOOD_DAY2))
status = svc.process_async_itinerary_generation(tid, database.SessionLocal)
prompt = seen["prompts"][0]
check("prompt lists the places with refs, kinds and per-day hours (Taj closed on Day 2 Fri)",
      f"{TAJ} | Taj Mahal | sight | 4.8 | D1 Thu 06:00-18:30 · D2 Fri closed · D3 Sat 06:00-18:30" in prompt
      and f"{FORT} | Agra Fort | sight | 4.6 | every trip day 09:00-17:00" in prompt, prompt[-1200:])
check("prompt has rule 12 and asks for placeRef", "12. OPENING HOURS (HARD RULE)" in prompt and '"placeRef"' in prompt)
check("no-hours places never reach the prompt", "Unlisted Ghat" not in prompt)
check("the worker read the pool from the cache (no Google call)", len(search.calls) == calls_at_submit)
check("the first answer got one correction naming the closed visit",
      len(seen["prompts"]) == 2 and "Day 2 Taj Mahal 09:00 AM: closed then (open closed that day)" in seen["prompts"][1],
      seen["prompts"][-1][-300:])
rows = saved(tid)
check("READY with the corrected plan", status == "READY" and trip_row(tid).itinerary_status == "READY"
      and {r[1] for r in rows if r[0] == 2} == {"Itimad-ud-Daulah", "Mehtab Bagh sunset"}, rows)
check("every venue saved with Google's place_id, hours_status open, verified, Google's coordinates",
      all(r[2] and r[3] == "open" and r[4] == "verified" for r in rows)
      and next(r for r in rows if r[1] == "Agra Fort")[5] == 27.1795, rows)
check("cache key carries the start weekday", cache_keys and cache_keys[-1].endswith(":wd3"), cache_keys[-1:])
check("counted once, when READY", used("gen_a") == 1)

# ---------------------------------------------------------------- B: still wrong after the correction -> dropped
u = new_user("gen_b")
tid_b = new_trip(u)
day2 = [act("09:00 AM", "Taj Mahal", TAJ, lat=27.1751),                                  # closed Friday: dropped
        act("10:00 AM", "Agra Fort again", FORT, lat=27.1795),                           # a repeat of Day 1: dropped
        act("11:30 AM", "Itimad-ud-Daulah tomb", None, loc="Itimad-ud-Daulah, Agra", lat=27.1929),  # no ref: by name
        act("01:00 PM", "Random Rooftop Cafe XYZ", None, "DINING", lat=27.18),           # not in the list: dropped
        act("06:30 PM", "Mehtab Bagh", MEHTAB, lat=27.1797),                             # 18:30+90 > 17:00: dropped
        act("07:00 PM", "Auto-rickshaw back to hotel", None, "TRANSIT", loc="Agra Cantt", lat=27.16)]
ai_provider.generate_itinerary = chain(plan(day2), plan(day2))
status = svc.process_async_itinerary_generation(tid_b, database.SessionLocal)
rows = saved(tid_b)
d2 = sorted(r[1] for r in rows if r[0] == 2)
check("READY after the correction attempt", status == "READY")
check("day 2 keeps only what is open: the name-matched tomb and the transit line",
      d2 == ["Auto-rickshaw back to hotel", "Itimad-ud-Daulah tomb"], d2)
check("the name match got the pool's place id; transit has none",
      next(r for r in rows if r[1] == "Itimad-ud-Daulah tomb")[2] == "pid_itimad_000"
      and next(r for r in rows if r[1].startswith("Auto"))[3] is None)
check("no closed place anywhere in the saved plan", "Taj Mahal" not in [r[1] for r in rows if r[0] == 2])

# ---------------------------------------------------------------- C: Google unreachable in the worker -> deleted
u = new_user("gen_c")
tid_c = new_trip(u)
FX.OP.STORE = FX.MemStore()                              # the cache is gone and Google is down
search.down = True
status = svc.process_async_itinerary_generation(tid_c, database.SessionLocal)
search.down = False
fail = svc.FAILURES.get(tid_c)
check("unreachable -> FAILED, the new trip and everything under it is deleted", status == "FAILED"
      and trip_row(tid_c) is None and saved(tid_c) == [] and fail == {"reason": "unreachable", "deleted": True, "user_id": "gen_c"}, fail)
check("... nothing counted", used("gen_c") == 0)
r = client.get(f"/api/trips/{tid_c}/itinerary", headers=u)
check("... the itinerary URL answers 410 with the reason for an hour",
      r.status_code == 410 and "wasn't made or counted" in r.json()["detail"], (r.status_code, r.text[:160]))
r = client.get(f"/api/trips/{tid_c}", headers=u)
check("... so does the trip URL", r.status_code == 410)
other = new_user("gen_other")
check("... another user gets a plain 404, not the reason", client.get(f"/api/trips/{tid_c}", headers=other).status_code == 404)

# ---------------------------------------------------------------- D: the AI fails -> deleted, not counted
u = new_user("gen_d")
tid_d = new_trip(u)
ai_provider.generate_itinerary = chain(None, fail="OPENAI: timeout; GROQ: http_500")
status = svc.process_async_itinerary_generation(tid_d, database.SessionLocal)
check("AI unreachable -> FAILED, deleted, reason unreachable", status == "FAILED" and trip_row(tid_d) is None
      and svc.FAILURES[tid_d]["reason"] == "unreachable" and used("gen_d") == 0)
u_e = new_user("gen_e")
tid_e = new_trip(u_e)
ai_provider.generate_itinerary = chain(plan([]), plan([]))           # an empty day twice: invalid
status = svc.process_async_itinerary_generation(tid_e, database.SessionLocal)
check("invalid output twice -> FAILED, deleted, reason invalid", status == "FAILED" and trip_row(tid_e) is None
      and svc.FAILURES[tid_e]["reason"] == "invalid")

# ---------------------------------------------------------------- E: a failed regenerate keeps the old plan
before = saved(tid)
with database.SessionLocal() as db:
    t = db.query(TripModel).filter_by(id=tid).first()
    t.itinerary_status = "GENERATING"
    db.commit()
ai_provider.generate_itinerary = chain(None, fail="OPENAI: timeout; GROQ: timeout")
status = svc.process_async_itinerary_generation(tid, database.SessionLocal)
check("regenerate fails -> FAILED, but the trip stays READY with its old plan", status == "FAILED"
      and trip_row(tid).itinerary_status == "READY" and saved(tid) == before and svc.FAILURES[tid]["deleted"] is False)
check("... no failure marker for a kept trip", client.get(f"/api/trips/{tid}/itinerary", headers={"Authorization": "Bearer gen_a"}).status_code == 200)

# a regenerate that fails while SAVING also keeps the old plan (the old itinerary is deleted in the same commit)
real_save = svc._save_transport_suggestions


def boom(*a, **k):
    raise RuntimeError("db hiccup")


svc._save_transport_suggestions = boom
ai_provider.generate_itinerary = chain(plan(GOOD_DAY2))
status = svc.process_async_itinerary_generation(tid, database.SessionLocal)
svc._save_transport_suggestions = real_save
check("a failure while saving the new plan keeps the old one", status == "FAILED" and saved(tid) == before)

# a successful regenerate is not counted again
ai_provider.generate_itinerary = chain(plan(GOOD_DAY2))
status = svc.process_async_itinerary_generation(tid, database.SessionLocal)
check("a successful regenerate is not counted twice", status == "READY" and used("gen_a") == 1)

# ---------------------------------------------------------------- the worker's FAILED event
import worker  # noqa: E402

events = []
worker.publish_trip_event = lambda **kw: events.append(kw)
u = new_user("gen_f")
tid_f = new_trip(u)
ai_provider.generate_itinerary = chain(None, fail="OPENAI: timeout")
svc.FAILURES.pop(tid_f, None)
status = svc.process_async_itinerary_generation(tid_f, database.SessionLocal)
fail = svc.FAILURES.pop(tid_f)
import task_queue  # noqa: E402

published = []


class FakeRedis:
    def publish(self, channel, payload):
        published.append(json.loads(payload))


real_conn = task_queue.redis_conn
task_queue.redis_conn = FakeRedis()
task_queue.publish_trip_event(trip_id=tid_f, status="FAILED", reason=fail["reason"], deleted=fail["deleted"],
                              user_id=fail["user_id"], message=svc.FAILURE_MESSAGES[fail["reason"]])
task_queue.redis_conn = real_conn
check("FAILED event carries reason, message, deleted and the owner (the trip row is gone)",
      published and published[0]["status"] == "FAILED" and published[0]["deleted"] is True
      and published[0]["user_id"] == "gen_f" and published[0]["reason"] == "unreachable" and published[0]["message"], published)

finish()
