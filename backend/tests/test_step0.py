"""
Step 0 backend checks against a throwaway SQLite DB + local Redis. No real AI calls:
AI_PROVIDER=mock for generation; OpenAI/Gemini HTTP is simulated for the provider tests.
Run from backend/: python -m tests.test_step0
"""
import json
import os
import sys
from unittest import mock

import dotenv

dotenv.load_dotenv = lambda *a, **k: None
os.environ["DATABASE_URL"] = "postgresql://x:y@127.0.0.1:1/none"
os.environ["AI_PROVIDER"] = "mock"
for k in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
    os.environ.pop(k, None)
from pathlib import Path
import tempfile

# backend/ on the import path, so this runs as `python -m tests.<name>` or `python tests/<name>.py` from backend/.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)
SCRATCH = tempfile.mkdtemp(prefix="voyageai_test_")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import database

db_path = os.path.join(SCRATCH, "app.db")
if os.path.exists(db_path):
    os.remove(db_path)
database.engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)

import main  # noqa: E402
from routers import ws_app  # noqa: E402
import trip_lifecycle  # noqa: E402
trip_lifecycle.PLANNER_AVAILABLE = True   # these checks are about creating trips
import open_places  # noqa: E402

open_places.enabled = lambda: False   # no Google here; the hours pool has its own tests
from fastapi.testclient import TestClient  # noqa: E402
from redis_client import redis_conn  # noqa: E402
from task_queue import TASK_QUEUE_KEY  # noqa: E402

ws_app.SessionLocal = database.SessionLocal
database.Base.metadata.create_all(bind=database.engine)
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if not cond and detail else ""))


client = TestClient(main.app)
client.__enter__()


def register(name, email):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": "secret123"})
    assert r.status_code == 200, r.text
    return r.json()["token"]


def save_jaipur_plan(trip_id):
    import budget_guard
    from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel
    from models_package import TripTransportModel
    from models_trip import TripModel
    from itinerary_service import calculate_day_date
    data = json.loads((BACKEND_DIR / "tests" / "fixtures" / "jaipur_plan.json").read_text(encoding="utf-8"))
    with database.SessionLocal() as s:
        t = s.query(TripModel).filter(TripModel.id == trip_id).one()
        s.add(ItineraryModel(id=f"itin_{trip_id}", trip_id=trip_id, version=1, status="READY", provider_name="MOCK",
                             created_at="t", updated_at="t"))
        for d in data["days"]:
            day_id = f"day_{trip_id}_{d['day_number']}"
            s.add(ItineraryDayModel(id=day_id, itinerary_id=f"itin_{trip_id}", day_number=d["day_number"], title=d["title"],
                                    date=calculate_day_date(t.start_date, d["day_number"]), summary=d["summary"]))
            s.flush()
            for n, a in enumerate(d["activities"]):
                s.add(ItineraryActivityModel(id=f"act_{trip_id}_{d['day_number']}_{n}", day_id=day_id, **a))
        for n, tr in enumerate(data["transports"]):
            s.add(TripTransportModel(id=f"trn_{trip_id}_{n}", trip_id=trip_id, **tr))
        t.budget = {**t.budget, "reserve": budget_guard.reserve_parts_for_trip(t, t.budget["targetAmount"])}
        t.itinerary_status = "READY"
        s.commit()


tok_a = register("Asha Tester", "asha@example.com")
tok_b = register("Bilal Tester", "bilal@example.com")
client.cookies.clear()

JAIPUR = {"name": "Jaipur", "region": "Rajasthan", "country": "India", "latitude": 26.9124, "longitude": 75.7873}
DELHI = {"name": "New Delhi", "region": "Delhi", "country": "India", "latitude": 28.6139, "longitude": 77.2090}
created_ids = set()

with client.websocket_connect("/ws/app") as ws_a, client.websocket_connect("/ws/app") as ws_b:
    def call(ws, action, payload, token):
        ws.send_json({"id": "x", "action": action, "payload": {**payload, "token": token}})
        while True:
            frame = ws.receive_json()
            if frame.get("id") == "x":
                return frame

    # ---------- 0b: budget amount, derived level, origin, adults/children
    f = call(ws_a, "trips:create", {
        "destination": JAIPUR, "origin": DELHI,
        "startDate": "2027-01-10", "endDate": "2027-01-12",
        "adultsCount": 2, "childrenCount": 2, "budgetAmount": 45000,
    }, tok_a)
    check("create trip with origin + budget", f["status"] == 200, f.get("error"))
    trip = f["data"] or {}
    trip_id = trip.get("id")
    created_ids.add(trip_id)
    check("budget amount saved (45000)", (trip.get("budget") or {}).get("targetAmount") == 45000, trip.get("budget"))
    # 45000 / (2 + 0.5*2 = 3 people) / 3 days = 5000/person/day -> MODERATE
    check("budget level derived (MODERATE)", (trip.get("budget") or {}).get("level") == "MODERATE", trip.get("budget"))
    check("origin reads back as New Delhi", (trip.get("origin") or {}).get("name") == "New Delhi", trip.get("origin"))
    check("adults/children saved", trip.get("adultsCount") == 2 and trip.get("childrenCount") == 2)

    f2 = call(ws_a, "trips:create", {
        "destination": JAIPUR, "origin": DELHI,
        "startDate": "2027-02-10", "endDate": "2027-02-11", "adultsCount": 1, "budgetAmount": 60000,
    }, tok_a)
    created_ids.add((f2.get("data") or {}).get("id"))
    from models_place import CityModel
    with database.SessionLocal() as s:
        delhi_rows = s.query(CityModel).filter(CityModel.name == "New Delhi").count()
    check("same starting city is reused, not duplicated", delhi_rows == 1, delhi_rows)
    check("big budget → LUXURY", ((f2.get("data") or {}).get("budget") or {}).get("level") == "LUXURY", f2.get("data"))

    f3 = call(ws_a, "trips:create", {"destination": JAIPUR, "startDate": "2027-03-01", "endDate": "2027-03-02",
                                     "adultsCount": 0, "childrenCount": 1}, tok_a)
    check("trip with no adult is rejected", f3["status"] == 400, f3)

    # REST read-back
    r = client.get(f"/api/trips/{trip_id}", headers={"Authorization": f"Bearer {tok_a}"})
    body = r.json()
    check("REST GET returns origin + budget", (body.get("origin") or {}).get("name") == "New Delhi"
          and body.get("budget", {}).get("targetAmount") == 45000, body.get("origin"))

    # ---------- a saved itinerary for the checks below (the plan the mock planner used to make for this trip)
    save_jaipur_plan(trip_id)

    # ---------- mark activity done
    f = call(ws_a, "trips:get_itinerary", {"trip_id": trip_id}, tok_a)
    days = (f.get("data") or {}).get("days") or []
    act_id = days[0]["activities"][0]["id"] if days else None
    check("itinerary exposes isDone", days and "isDone" in days[0]["activities"][0])
    f = call(ws_a, "trips:set_activity_done", {"trip_id": trip_id, "activity_id": act_id, "done": True}, tok_a)
    check("mark activity done", f["status"] == 200 and f["data"]["isDone"] is True
          and f["data"]["progress"]["completedActivitiesCount"] == 1, f)
    f = call(ws_a, "trips:set_activity_done", {"trip_id": trip_id, "activity_id": act_id, "done": False}, tok_a)
    check("undo mark done", f["status"] == 200 and f["data"]["isDone"] is False
          and f["data"]["progress"]["completedActivitiesCount"] == 0, f)
    f = call(ws_b, "trips:set_activity_done", {"trip_id": trip_id, "activity_id": act_id, "done": True}, tok_b)
    check("other user cannot mark done", f["status"] == 404, f)

    # ---------- 0a: every trip action refuses another user's trip
    actions = ["trips:get_itinerary", "trips:get_stays", "trips:add_stay", "trips:get_transports",
               "trips:add_transport", "trips:get_expenses", "trips:add_expense", "trips:weather_replan",
               "trips:optimize_day", "trips:budget_rebalance_propose", "trips:budget_rebalance_apply",
               "trips:budget_rebalance_undo", "trips:budget_rebalance_status", "trips:refine", "trips:regenerate_itinerary",
               "trips:swap_activity", "trips:delete"]
    refused = []
    for action in actions:
        f = call(ws_b, action, {"trip_id": trip_id, "activity_id": act_id, "day_id": "x"}, tok_b)
        if f["status"] != 404:
            refused.append((action, f["status"]))
    check("all 17 trip actions refuse another user's trip", not refused, refused)
    for action in actions[:3]:
        f = call(ws_b, action, {"trip_id": trip_id}, None)
        if f["status"] != 401:
            refused.append((action, "no-login", f["status"]))
    check("trip actions require login", not refused, refused)

    # ---------- 0c: smart actions end to end by tap (mock AI, real weather horizon logic)
    f = call(ws_a, "trips:optimize_day", {"trip_id": trip_id, "day_id": days[0]["id"]}, tok_a)
    check("optimize day works on own trip", f["status"] == 200, f.get("error"))
    f = call(ws_a, "trips:budget_rebalance_propose", {"trip_id": trip_id, "amount": 5000}, tok_a)
    check("Budget AI preview works on own trip", f["status"] == 200, f.get("error"))

    # ---------- Budget AI: propose -> apply -> undo over WS, and the REST mirrors / error codes
    hdr = {"Authorization": f"Bearer {tok_a}"}
    prop = f.get("data") or {}
    rec_ids = [c["id"] for c in prop.get("changes", []) if c.get("recommended")]
    check("preview has a proposal id and a direction", bool(prop.get("proposalId")) and prop.get("direction") in ("CUT", "UPGRADE"), prop)
    f = call(ws_a, "trips:budget_rebalance_apply", {"trip_id": trip_id, "proposalId": prop.get("proposalId"),
                                                    "changeIds": rec_ids, "amount": 5000}, tok_a)
    check("apply saves the budget and the changes", f["status"] == 200 and f["data"]["budget"]["targetAmount"] == 5000
          and f["data"]["applied"] == len(rec_ids) and f["data"].get("undoId"), f)
    undo_id = (f.get("data") or {}).get("undoId")
    f2 = call(ws_a, "trips:budget_rebalance_apply", {"trip_id": trip_id, "proposalId": prop.get("proposalId"),
                                                     "changeIds": rec_ids, "amount": 5000}, tok_a)
    check("a second apply of the same preview is 410", f2["status"] == 410, f2)
    f = call(ws_a, "trips:budget_rebalance_status", {"trip_id": trip_id}, tok_a)
    check("status reports the last undo", f["status"] == 200 and (f["data"].get("lastUndo") or {}).get("undoId") == undo_id, f)
    f = call(ws_b, "trips:budget_rebalance_undo", {"trip_id": trip_id, "undoId": undo_id}, tok_b)
    check("another user cannot undo", f["status"] == 404, f)
    f = call(ws_a, "trips:budget_rebalance_undo", {"trip_id": trip_id, "undoId": undo_id}, tok_a)
    check("undo restores the old budget", f["status"] == 200 and f["data"]["budget"]["targetAmount"] == 45000, f)
    r = client.post(f"/api/trips/{trip_id}/budget/rebalance", json={"amount": 5000}, headers=hdr)
    check("REST preview works", r.status_code == 200 and r.json().get("proposalId"), r.text[:200])
    r = client.post(f"/api/trips/{trip_id}/budget/rebalance", json={"amount": 5}, headers=hdr)
    check("REST preview rejects a silly amount (400)", r.status_code == 400, r.text[:200])
    r = client.post(f"/api/trips/{trip_id}/budget/rebalance/nope/apply", json={"changeIds": [], "amount": 5000}, headers=hdr)
    check("REST apply of an unknown preview is 410", r.status_code == 410, r.text[:200])
    r = client.post(f"/api/trips/{trip_id}/budget/rebalance/none/apply", json={"changeIds": [], "amount": 40000}, headers=hdr)
    check("REST apply with no preview saves the budget only", r.status_code == 200
          and r.json()["budget"]["targetAmount"] == 40000, r.text[:200])
    r = client.get(f"/api/trips/{trip_id}/budget/rebalance/status", headers={"Authorization": f"Bearer {tok_b}"})
    check("REST status refuses another user's trip", r.status_code == 404, r.text[:200])
    f = call(ws_a, "trips:weather_replan", {"trip_id": trip_id}, tok_a)
    check("weather replan far ahead says no forecast yet (no fake weather)",
          f["status"] == 400 and "16 days" in (f.get("error") or ""), f)

client.__exit__(None, None, None)

# ---------- 0d: OpenAI first, Gemini backup (simulated HTTP)
import ai_provider  # noqa: E402
import openai_client  # noqa: E402


class FakeResp:
    def __init__(self, status, payload):
        self.status_code = status
        self._payload = payload
        self.text = json.dumps(payload)

    def json(self):
        return self._payload


openai_ok = FakeResp(200, {"choices": [{"message": {"content": '{"alternatives": [1]}'}, "finish_reason": "stop"}]})
gemini_ok = FakeResp(200, {"candidates": [{"content": {"parts": [{"text": '{"alternatives": [2]}'}]}}]})

os.environ["AI_PROVIDER"] = "openai"
os.environ["OPENAI_API_KEY"] = "test-key"
os.environ["GEMINI_API_KEY"] = "test-key"
seen = []


def fake_post(url, **kw):
    seen.append("openai" if "openai.com" in url else "gemini")
    return openai_ok if "openai.com" in url else gemini_ok


with mock.patch("requests.post", side_effect=fake_post):
    out = json.loads(ai_provider.complete_json("say json"))
check("openai used first when it works", out == {"alternatives": [1]} and seen == ["openai"], seen)

seen.clear()


def fake_post_429(url, **kw):
    seen.append("openai" if "openai.com" in url else "gemini")
    return FakeResp(429, {"error": "rate"}) if "openai.com" in url else gemini_ok


with mock.patch("requests.post", side_effect=fake_post_429):
    out = json.loads(ai_provider.complete_json("say json"))
check("gemini backup when openai is rate-limited", out == {"alternatives": [2]} and seen[0] == "openai", seen)

with mock.patch("requests.post", side_effect=fake_post_429):
    prov = ai_provider.get_ai_provider()
    recs = prov.generate_refinement_actions("swap", {"days": []}) if False else None
check("provider chain is OpenAI then Gemini", [p.__class__.__name__ for p in prov.providers] == ["OpenAIProvider", "GeminiProvider"])

os.environ.pop("OPENAI_API_KEY")
seen.clear()
with mock.patch("requests.post", side_effect=fake_post):
    out = json.loads(ai_provider.complete_json("say json"))
check("no OpenAI key → Gemini serves the call", out == {"alternatives": [2]} and seen == ["gemini"], seen)

# cost guard: OpenAI classifier with Gemini backup, fail closed when both fail
import cost_guard  # noqa: E402

os.environ["OPENAI_API_KEY"] = "test-key"
cost_guard._guard = None
openai_intent = FakeResp(200, {"choices": [{"message": {"content": '{"intent": "travel", "unambiguous": true}'},
                                          "finish_reason": "stop"}]})
with mock.patch("requests.post", return_value=openai_intent):
    allowed, gate, _ = cost_guard.evaluate_cost_guards("best time to visit Amber Fort?")
check("cost guard accepts travel via OpenAI", allowed and gate == "PASSED_TO_LLM", gate)
cost_guard._guard = None
with mock.patch("requests.post", side_effect=Exception("network down")):
    allowed, gate, _ = cost_guard.evaluate_cost_guards("best time to visit Amber Fort?")
check("cost guard fails closed when every classifier fails", not allowed, gate)
cost_guard._guard = None

# cleanup: queued jobs from this test only
removed = 0
for raw in redis_conn.lrange(TASK_QUEUE_KEY, 0, -1):
    if any(tid and tid in raw for tid in created_ids):
        removed += redis_conn.lrem(TASK_QUEUE_KEY, 0, raw)
for key in redis_conn.scan_iter("rl:*"):
    redis_conn.delete(key)
print(f"removed {removed} queued test jobs")

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
