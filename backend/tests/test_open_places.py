"""
The place pool with opening hours (backend/open_places.py). Google is always simulated (a fake search_fn); the
cache is an in-memory store; the clock is patched. Run from backend/: python -m tests.test_open_places
"""
import asyncio
import os
import sys
from pathlib import Path
from unittest import mock

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

import open_places as OP  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


class MemStore:
    def __init__(self):
        self.d = {}

    def get(self, key):
        return self.d.get(key)

    def set(self, key, value, ttl=OP.CACHE_TTL_S):
        self.d[key] = value


CLOCK = {"t": 1_000_000.0}
OP._now = lambda: CLOCK["t"]


def per(oday, oh, om, cday, ch, cm):
    return {"open": {"day": oday, "hour": oh, "minute": om}, "close": {"day": cday, "hour": ch, "minute": cm}}


# ---------------------------------------------------------------- week_from_periods
# Google day 0 = Sunday. Week index 0 = Monday.
daily = [per(d, 9, 0, d, 17, 0) for d in range(7)]
w = OP.week_from_periods(daily)
check("daily 9-5 on every weekday", w == [[(540, 1020)]] * 7, w)
taj = [per(d, 6, 0, d, 18, 30) for d in range(7) if d != 5]          # closed Friday (Google day 5)
w = OP.week_from_periods(taj)
check("closed weekday: Friday (index 4) empty, others open", w[4] == [] and w[0] == [(360, 1110)], w)
check("Sunday = Google day 0 maps to index 6", OP.week_from_periods([per(0, 10, 0, 0, 12, 0)])[6] == [(600, 720)])
split = [per(1, 9, 0, 1, 13, 0), per(1, 14, 0, 1, 18, 0)]
check("split day: two pairs on Monday", OP.week_from_periods(split)[0] == [(540, 780), (840, 1080)])
bar = [per(5, 18, 0, 6, 2, 0)]                                       # Fri 18:00 -> Sat 02:00
w = OP.week_from_periods(bar)
check("overnight: Friday to midnight, Saturday from midnight", w[4] == [(1080, 1440)] and w[5] == [(0, 120)], w)
wrap = [per(6, 20, 0, 0, 1, 0)]                                      # Sat 20:00 -> Sun 01:00
w = OP.week_from_periods(wrap)
check("Saturday night into Sunday wraps the week", w[5] == [(1200, 1440)] and w[6] == [(0, 60)], w)
check("24/7 (no close) is open all day every day",
      OP.week_from_periods([{"open": {"day": 0, "hour": 0, "minute": 0}}]) == [[(0, 1440)]] * 7)
check("no periods -> None (no hours)", OP.week_from_periods(None) is None and OP.week_from_periods([]) is None)
check("touching periods are merged", OP.week_from_periods([per(1, 9, 0, 1, 12, 0), per(1, 12, 0, 1, 15, 0)])[0] == [(540, 900)])

# ---------------------------------------------------------------- slots
check("09:30 AM sightseeing = 90 min visit", OP.slot_window("09:30 AM", "SIGHTSEEING") == (570, 660, 90))
check("9 AM", OP.slot_window("9 AM", "DINING") == (540, 600, 60))
check("9:00am", OP.slot_window("9:00am", None)[0] == 540)
check("21:00 (24 h)", OP.slot_window("21:00", "DINING") == (1260, 1320, 60))
check("12:30 PM", OP.slot_window("12:30 PM", "DINING")[0] == 750)
check("12 AM is midnight", OP.slot_window("12 AM", "DINING")[0] == 0)
check("Morning window", OP.slot_window("Morning", "SIGHTSEEING") == (540, 720, 90))
check("Evening window", OP.slot_window("Evening", None)[:2] == (960, 1200))
check("Flexible / empty / junk = the whole day",
      OP.slot_window("Flexible", None)[:2] == (0, 1440) and OP.slot_window("", None)[:2] == (0, 1440)
      and OP.slot_window("whenever", None)[:2] == (0, 1440))

# ---------------------------------------------------------------- is_open
def place(week, name="X", pid="pid_x_000000", types=("tourist_attraction",), rating=4.0):
    return OP.OpenPlace(ref=OP.ref_of(pid), place_id=pid, name=name, lat=27.17, lng=78.04, types=list(types),
                        rating=rating, week=week, fetched_at=CLOCK["t"])


tajp = place(OP.week_from_periods(taj), "Taj Mahal", "pid_taj_00000")
FRI, SAT = "2026-12-11", "2026-12-12"                               # 11 Dec 2026 is a Friday
check("closed day: Taj on Friday at 9 AM is closed", not OP.is_open(tajp, FRI, "09:00 AM", "SIGHTSEEING"))
check("open day: Taj on Saturday at 9 AM is open", OP.is_open(tajp, SAT, "09:00 AM", "SIGHTSEEING"))
check("visit ending after closing is closed: 17:30 + 90 > 18:30", not OP.is_open(tajp, SAT, "05:30 PM", "SIGHTSEEING"))
check("visit ending exactly at closing is open: 17:00 + 90 = 18:30", OP.is_open(tajp, SAT, "05:00 PM", "SIGHTSEEING"))
check("before opening is closed", not OP.is_open(tajp, SAT, "05:00 AM", "SIGHTSEEING"))
check("Flexible on a closed day is closed", not OP.is_open(tajp, FRI, "Flexible", "SIGHTSEEING"))
check("Night window with no open stretch is closed; Evening has 16:00-17:30", not OP.is_open(tajp, SAT, "Night", "SIGHTSEEING")
      and OP.is_open(tajp, SAT, "Evening", "SIGHTSEEING"))
lunch = place(OP.week_from_periods(split), "Lunch break museum", "pid_split_0000")
MON = "2026-12-07"
check("split day: a visit across the lunch break is closed", not OP.is_open(lunch, MON, "12:00 PM", "SIGHTSEEING"))
check("split day: after the break is open", OP.is_open(lunch, MON, "02:30 PM", "SIGHTSEEING"))
barp = place(OP.week_from_periods(bar), "Bar", "pid_bar_000000", ("bar",))
check("past midnight: Friday 11:30 PM for 60 min is open (open to Sat 02:00)",
      OP.is_open(barp, FRI, "11:30 PM", "DINING"))
check("hours_text", OP.hours_text(tajp, SAT) == "06:00-18:30" and OP.hours_text(tajp, FRI) == "closed")
check("kind: food vs sight", barp.kind == "food" and tajp.kind == "sight")

# ---------------------------------------------------------------- get_places_with_hours
AGRA = {"name": "Agra", "region": "Uttar Pradesh", "latitude": 27.1767, "longitude": 78.0081}


def res(pid, name, lat=27.17, lng=78.04, periods=daily, rating=4.2, types=("tourist_attraction",), status="OPERATIONAL"):
    return {"place_id": pid, "name": name, "latitude": lat, "longitude": lng, "periods": periods, "rating": rating,
            "types": list(types), "business_status": status}


class FakeGoogle:
    def __init__(self, data):
        self.data, self.calls = data, []

    def __call__(self, query, bias):
        self.calls.append((query, bias))
        for key, rows in self.data.items():
            if key in query:
                return rows
        return []


OP.STORE = MemStore()
g = FakeGoogle({
    "top tourist attractions": [res("pid_taj_00000", "Taj Mahal", periods=taj, rating=4.8),
                                res("pid_fort_0000", "Agra Fort", rating=4.6),
                                res("pid_ghat_0000", "Some Ghat", periods=None),                # no hours: out
                                res("pid_shut_0000", "Shut Museum", status="CLOSED_PERMANENTLY"),  # closed: out
                                res("pid_far_00000", "Delhi Gate", lat=28.6, lng=77.2),          # 190 km: out
                                res("pid_abroad_00", "Abroad", lat=40.0, lng=10.0)],             # outside India
    "restaurants": [res("pid_pinch_000", "Pinch of Spice", types=("restaurant",), rating=4.3),
                    res("pid_fort_0000", "Agra Fort", rating=4.6)],                              # duplicate
    "museums": [res("pid_mus_00000", "Taj Museum", rating=4.0)],
})
pool = OP.get_places_with_hours(AGRA, ["CULTURE"], search_fn=g)
names = [p.name for p in pool]
check("three queries: two base + the style", len(g.calls) == 3, [c[0] for c in g.calls])
check("queries name the destination and region", all("Agra, Uttar Pradesh" in c[0] for c in g.calls))
check("bias circle around the destination", g.calls[0][1] == (27.1767, 78.0081, OP.BIAS_RADIUS_M))
check("deduped by place_id", names.count("Agra Fort") == 1, names)
check("no-hours, closed, far and foreign places are left out",
      not {"Some Ghat", "Shut Museum", "Delhi Gate", "Abroad"} & set(names), names)
check("best rated first", names[0] == "Taj Mahal", names)
check("stable refs", pool[0].ref == OP.ref_of("pid_taj_00000") and pool[0].ref.startswith("P") and len(pool[0].ref) == 8)
check("the Taj keeps its Friday closure", pool[0].week[4] == [])

# cache: everything fresh -> no Google call
g2 = FakeGoogle({})
again = OP.get_places_with_hours(AGRA, ["CULTURE"], search_fn=g2)
check("fresh cache: no Google call and the same pool", g2.calls == [] and [p.place_id for p in again] == [p.place_id for p in pool])

# a new style runs only its own query
g3 = FakeGoogle({"parks": [res("pid_park_0000", "Mehtab Bagh", rating=4.4)]})
more = OP.get_places_with_hours(AGRA, ["CULTURE", "RELAXED"], search_fn=g3)
check("a new style runs only its new query", len(g3.calls) == 1 and "parks" in g3.calls[0][0], g3.calls)
check("... and the pool has the old and the new places", {"Mehtab Bagh", "Taj Mahal"} <= {p.name for p in more})

# one stale query: only that one is re-run; a place it drops leaves its list but stays via another query
CLOCK["t"] += 3 * 24 * 3600
OP.STORE.set(f"{OP.QUERY_KEY}{OP._dest_key(AGRA)}:{OP._query_key(OP.queries_for(AGRA, [])[1])}",
             {"ids": ["pid_pinch_000", "pid_fort_0000"], "fetched_at": CLOCK["t"] - OP.CACHE_TTL_S - 1})
g4 = FakeGoogle({"restaurants": [res("pid_pinch_000", "Pinch of Spice", types=("restaurant",), rating=4.3)]})
p4 = OP.get_places_with_hours(AGRA, ["CULTURE"], search_fn=g4)
qlist = OP.STORE.get(f"{OP.QUERY_KEY}{OP._dest_key(AGRA)}:{OP._query_key(OP.queries_for(AGRA, [])[1])}")
check("only the stale query goes to Google", len(g4.calls) == 1 and "restaurants" in g4.calls[0][0], g4.calls)
check("a dropped place leaves that query's list", qlist["ids"] == ["pid_pinch_000"], qlist)
check("... but stays in the pool through the other query", "Agra Fort" in {p.name for p in p4})

# 5 days later every query is re-run
CLOCK["t"] += 5 * 24 * 3600
g5 = FakeGoogle({"top tourist attractions": [res("pid_taj_00000", "Taj Mahal", periods=taj, rating=4.8)]})
OP.get_places_with_hours(AGRA, ["CULTURE"], search_fn=g5)
check("after 5 days the queries are fetched again", len(g5.calls) == 3, len(g5.calls))

# an updated place (a swap's details call) is what the pool sees next
newer = place(OP.week_from_periods([per(d, 10, 0, d, 16, 0) for d in range(7)]), "Taj Mahal", "pid_taj_00000", rating=4.8)
OP.upsert_place(newer)
p6 = OP.get_places_with_hours(AGRA, ["CULTURE"], search_fn=FakeGoogle({}))
taj_now = next(p for p in p6 if p.place_id == "pid_taj_00000")
check("upsert_place updates the hours the pool returns", taj_now.week[4] == [(600, 960)], taj_now.week[4])

# Google unreachable
OP.STORE = MemStore()


def down(query, bias):
    from services.google_maps_service import GoogleUnreachable
    raise GoogleUnreachable("network")


try:
    OP.get_places_with_hours(AGRA, [], search_fn=down)
    check("unreachable raises PlacesUnavailable", False)
except OP.PlacesUnavailable:
    check("unreachable raises PlacesUnavailable", True)


def quota(query, bias):
    from services.google_maps_service import GoogleQuotaError
    raise GoogleQuotaError("textsearch")


try:
    OP.get_places_with_hours(AGRA, [], search_fn=quota)
    check("quota raises PlacesUnavailable", False)
except OP.PlacesUnavailable:
    check("quota raises PlacesUnavailable", True)


def slow(query, bias):
    import time as _t
    _t.sleep(0.5)
    return []


try:
    OP.get_places_with_hours(AGRA, [], search_fn=slow, time_limit_s=0.1)
    check("too slow raises PlacesUnavailable", False)
except OP.PlacesUnavailable:
    check("too slow raises PlacesUnavailable", True)
check("nothing cached after a failure", OP.STORE.d == {}, list(OP.STORE.d))
g7 = FakeGoogle({})
OP.get_places_with_hours(AGRA, [], search_fn=g7)
OP.get_places_with_hours(AGRA, [], search_fn=g7)
check("an empty answer is kept for an hour only", len(g7.calls) == 2
      and all(v.get("ttl") == OP.EMPTY_TTL_S for v in OP.STORE.d.values()), len(g7.calls))
CLOCK["t"] += OP.EMPTY_TTL_S + 1
OP.get_places_with_hours(AGRA, [], search_fn=g7)
check("... and asked again after the hour", len(g7.calls) == 4, len(g7.calls))
check("style query cap: at most 3 style queries",
      len(OP.queries_for(AGRA, ["CULTURE", "NATURE", "FOODIE", "NIGHTLIFE", "LUXURY"])) == 5)

# ---------------------------------------------------------------- open_at / prompt block
fort = place(OP.week_from_periods(daily), "Agra Fort", "pid_fort_0000", rating=4.6)
pinch = place(OP.week_from_periods(daily), "Pinch", "pid_pinch_000", ("restaurant",), rating=4.3)
pl = [tajp, fort, pinch]
check("open_at Friday 9 AM: not the Taj", [p.name for p in OP.open_at(pl, FRI, "09:00 AM", "SIGHTSEEING")] == ["Agra Fort", "Pinch"])
check("open_at with exclude and kind", [p.name for p in OP.open_at(pl, SAT, "10:00 AM", "SIGHTSEEING",
                                                                   exclude_place_ids=["pid_fort_0000"], kind="sight")] == ["Taj Mahal"])
block = OP.pool_prompt_block(pl, [FRI, SAT])
check("prompt block: ref, name, weekday hours; same-every-day collapsed",
      f"{tajp.ref} | Taj Mahal | sight | 4.0 | D1 Fri closed · D2 Sat 06:00-18:30" in block
      and "Agra Fort | sight | 4.6 | every trip day 09:00-17:00" in block, block)
check("prompt block drops places closed on every trip day",
      "Taj Mahal" not in OP.pool_prompt_block([tajp], [FRI]))

# ---------------------------------------------------------------- swap guard
TRIP = type("T", (), {"destination": AGRA, "preferences_snapshot": {}})()
try:
    OP.require_open_at_slot(TRIP, FRI, "09:00 AM", "SIGHTSEEING", {"placeId": "pid_taj_00000"}, pool=pl)
    check("swap guard: closed -> PLACE_CLOSED with hours", False)
except OP.PlaceClosed as e:
    check("swap guard: closed -> PLACE_CLOSED with hours", e.code == "PLACE_CLOSED" and e.hours == "closed", e.message)
got = OP.require_open_at_slot(TRIP, SAT, "09:00 AM", "SIGHTSEEING", {"name": "Taj Mahal Agra"}, pool=pl)
check("swap guard: found by name in the pool when open", got.place_id == "pid_taj_00000")
OP.STORE = MemStore()
fetched = []
outside = OP.require_open_at_slot(TRIP, SAT, "10:00 AM", "SIGHTSEEING", {"name": "Itimad-ud-Daulah"}, pool=pl,
                                  resolve_fn=lambda *a, **k: ({"place_id": "pid_itimad_00"}, "ok"),
                                  fetch_fn=lambda pid: fetched.append(pid) or place(OP.week_from_periods(daily), "Itimad", pid))
check("swap guard: a place outside the pool is looked up once", outside.place_id == "pid_itimad_00" and fetched == ["pid_itimad_00"])
try:
    OP.require_open_at_slot(TRIP, SAT, "10:00 AM", "SIGHTSEEING", {"name": "Ghat"}, pool=pl,
                            resolve_fn=lambda *a, **k: ({"place_id": "pid_ghat_0000"}, "ok"), fetch_fn=lambda pid: None)
    check("swap guard: no hours -> NO_HOURS", False)
except OP.PlaceClosed as e:
    check("swap guard: no hours -> NO_HOURS", e.code == "NO_HOURS")
try:
    OP.require_open_at_slot(TRIP, SAT, "10:00 AM", "SIGHTSEEING", {"name": "Nowhere"}, pool=pl,
                            resolve_fn=lambda *a, **k: (None, "no_results"))
    check("swap guard: unknown -> NOT_FOUND", False)
except OP.PlaceClosed as e:
    check("swap guard: unknown -> NOT_FOUND", e.code == "NOT_FOUND")
try:
    OP.require_open_at_slot(TRIP, SAT, "10:00 AM", "SIGHTSEEING", {"name": "Somewhere"}, pool=pl,
                            resolve_fn=lambda *a, **k: (None, "unavailable"))
    check("swap guard: Google down -> PlacesUnavailable", False)
except OP.PlacesUnavailable:
    check("swap guard: Google down -> PlacesUnavailable", True)

# ---------------------------------------------------------------- Google layer: the hours mask only when asked
import services.google_maps_service as gms  # noqa: E402


class FakeResp:
    status_code = 200

    def __init__(self, body):
        self._b = body

    def json(self):
        return self._b


class FakeClient:
    calls = []

    def __init__(self, *a, **k):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def post(self, url, headers=None, json=None):
        FakeClient.calls.append((headers, json))
        return FakeResp({"places": [{"id": "pid_a_0000000", "displayName": {"text": "A"},
                                     "location": {"latitude": 27.1, "longitude": 78.0},
                                     "regularOpeningHours": {"periods": daily}, "businessStatus": "OPERATIONAL"}]})


async def _no_cache_get(key):
    return None


async def _no_cache_set(*a, **k):
    return None


async def _not_paused(*a):
    return False


with mock.patch.object(gms, "GOOGLE_MAPS_SERVER_KEY", "k"), mock.patch.object(gms.httpx, "AsyncClient", FakeClient), \
        mock.patch.object(gms.cache, "get", _no_cache_get), mock.patch.object(gms.cache, "set", _no_cache_set), \
        mock.patch.object(gms, "is_paused", _not_paused):
    plain = asyncio.run(gms.text_search_places("taj mahal agra"))
    hrs = asyncio.run(gms.text_search_places("taj mahal agra", with_hours=True, page_size=20))
check("default mask unchanged (no hours)", FakeClient.calls[0][0]["X-Goog-FieldMask"] == gms.TEXT_SEARCH_FIELDS
      and "periods" not in plain[0])
check("with_hours: periods + businessStatus + rating in the mask, pageSize 20",
      "regularOpeningHours.periods" in FakeClient.calls[1][0]["X-Goog-FieldMask"]
      and "businessStatus" in FakeClient.calls[1][0]["X-Goog-FieldMask"]
      and "rating" in FakeClient.calls[1][0]["X-Goog-FieldMask"] and FakeClient.calls[1][1]["pageSize"] == 20)
check("with_hours: periods returned", hrs[0]["periods"] == daily and hrs[0]["business_status"] == "OPERATIONAL")
with mock.patch.object(gms, "GOOGLE_MAPS_SERVER_KEY", ""), \
        mock.patch.object(gms.cache, "get", _no_cache_get):
    try:
        asyncio.run(gms.text_search_places("x y z", with_hours=True, strict=True))
        check("strict + no key raises GoogleUnreachable", False)
    except gms.GoogleUnreachable:
        check("strict + no key raises GoogleUnreachable", True)
    check("not strict + no key still returns []", asyncio.run(gms.text_search_places("x y z")) == [])

print(f"\n{sum(results)}/{len(results)} passed", flush=True)
sys.exit(0 if all(results) else 1)
