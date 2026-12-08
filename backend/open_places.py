"""
The trip's place pool: real places near the destination, each with its weekly opening hours, gathered BEFORE the
AI plans (PLAN.md "Trip AI: open places first", T1-T8).

get_places_with_hours() is THE function (Part 2 exposes it as the only AI tool): a few Places Text Search (New)
calls for the destination, each place's regularOpeningHours.periods turned into a Week = 7 lists (Mon..Sun) of
(start_min, end_min) pairs. Generation, Budget AI and swaps pick only places that are open at that date and time.

Rules:
- Places with no hours on Google are left out (T5: unreliable), and so are places Google marks closed.
- Only Google's own data is used. Nothing is invented; an empty pool is an error for the caller, never padded.
- Google unreachable / quota / paused / no key / too slow -> PlacesUnavailable. The caller fails cleanly (T7).

Cache (T3), 5 days, updated piece by piece, never wiped as a whole:
  op:place:v1:{place_id}             one place (name, position, types, rating, week); rewritten, and its 5-day
                                     clock restarted, by any look-up that returns it
  op:query:v1:{dest_key}:{query_key} {"ids": [...], "fetched_at": t}: what one search returned; re-run on Google
                                     only when missing or older than 5 days (or when a place it lists has expired)
A new travel style runs only its own query. A place a re-run query no longer returns leaves that query's list;
its own entry expires on its TTL unless another query still returns it.
Logs: counts only (never names, queries or keys).
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

CACHE_TTL_S = 5 * 24 * 3600
EMPTY_TTL_S = 3600             # a search that found nothing usable is asked again after an hour, not 5 days
PAGE_SIZE = 20
BIAS_RADIUS_M = 25000          # a preference for Google, not a filter
POOL_RADIUS_KM = 50.0          # the filter: day trips (Fatehpur Sikri from Agra, 37 km) are in, other cities are out
TIME_LIMIT_S = 8.0
MAX_STYLE_QUERIES = 3
MAX_PROMPT_PLACES = 60
PLACE_KEY = "op:place:v1:"
QUERY_KEY = "op:query:v1:"

BASE_QUERIES = ("top tourist attractions in {d}", "restaurants in {d}")
STYLE_QUERIES = {
    "RELAXED": "parks and gardens in {d}",
    "RELAXATION": "parks and gardens in {d}",
    "ADVENTURE": "adventure activities in {d}",
    "FOODIE": "famous local food places in {d}",
    "CULTURE": "museums and historical monuments in {d}",
    "CULTURAL": "museums and historical monuments in {d}",
    "NATURE": "nature spots and viewpoints in {d}",
    "LUXURY": "spas and fine dining in {d}",
    "BUDGET": "free entry attractions in {d}",
    "NIGHTLIFE": "bars and night markets in {d}",
}

# How long a visit takes (minutes): the whole visit must fit inside the open hours.
VISIT_MIN = {"SIGHTSEEING": 90, "DINING": 60, "RELAXATION": 60}
DEFAULT_VISIT_MIN = 60
# Word slots: the AddToItineraryModal labels (Morning 9-12, Afternoon 12-4, Evening 4-8).
WORD_WINDOWS = {"morning": (9 * 60, 12 * 60), "lunch": (12 * 60, 15 * 60), "midday": (11 * 60, 15 * 60),
                "afternoon": (12 * 60, 16 * 60), "evening": (16 * 60, 20 * 60), "dinner": (19 * 60, 23 * 60),
                "night": (19 * 60, 24 * 60)}
FOOD_TYPES = {"restaurant", "cafe", "bakery", "bar", "meal_takeaway", "meal_delivery", "food", "food_court",
              "coffee_shop", "tea_house", "dessert_shop", "sweets_shop", "pub", "night_club", "ice_cream_shop"}
CLOSED_STATUSES = {"CLOSED_PERMANENTLY", "CLOSED_TEMPORARILY"}
DAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

Week = List[List[Tuple[int, int]]]


def enabled() -> bool:
    """The hours steps run for a real AI provider. AI_PROVIDER=mock (tests, offline dev) plans invented data that is
    never sent to Google, like place_verify.should_verify. Tests that cover this module patch it to True."""
    import os
    return (os.getenv("AI_PROVIDER") or "").strip().lower() != "mock"


class PlacesUnavailable(Exception):
    """Google could not be reached (no key, quota / paused, network or HTTP error, too slow)."""


class PlaceClosed(Exception):
    """A swap target that may not be shown: closed at that time, no hours on Google, or not found.
    code: PLACE_CLOSED | NO_HOURS | NOT_FOUND."""

    def __init__(self, code: str, message: str, hours: str = ""):
        super().__init__(message)
        self.code, self.message, self.hours = code, message, hours


@dataclass
class OpenPlace:
    ref: str
    place_id: str
    name: str
    lat: float
    lng: float
    types: List[str] = field(default_factory=list)
    rating: Optional[float] = None
    week: Week = field(default_factory=lambda: [[] for _ in range(7)])
    fetched_at: float = 0.0

    @property
    def kind(self) -> str:
        return "food" if any(t in FOOD_TYPES or t.endswith("_restaurant") for t in self.types) else "sight"

    def to_json(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_json(d: Dict[str, Any]) -> "OpenPlace":
        return OpenPlace(ref=d["ref"], place_id=d["place_id"], name=d["name"], lat=float(d["lat"]), lng=float(d["lng"]),
                         types=list(d.get("types") or []), rating=d.get("rating"),
                         week=[[(int(a), int(b)) for a, b in day] for day in d["week"]],
                         fetched_at=float(d.get("fetched_at") or 0))


def ref_of(place_id: str) -> str:
    """Stable short id for the prompt ("P" + 7 hex): the same place has the same ref in every pool and cached plan."""
    return "P" + hashlib.sha1(place_id.encode("utf-8")).hexdigest()[:7]


# ---------------------------------------------------------------- the store (Redis, in-memory when Redis is down)

_now: Callable[[], float] = time.time       # tests patch this


class _Store:
    def __init__(self):
        self._mem: Dict[str, Tuple[float, str]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        try:
            from redis_client import redis_conn
            raw = redis_conn.get(key)
            return json.loads(raw) if raw else None
        except Exception:
            with self._lock:
                hit = self._mem.get(key)
            if hit and hit[0] > time.time():
                return json.loads(hit[1])
            return None

    def set(self, key: str, value: Any, ttl: int = CACHE_TTL_S) -> None:
        raw = json.dumps(value)
        try:
            from redis_client import redis_conn
            redis_conn.set(key, raw, ex=ttl)
        except Exception:
            with self._lock:
                self._mem[key] = (time.time() + ttl, raw)


STORE = _Store()


def upsert_place(p: OpenPlace) -> None:
    """Write one place (its 5-day clock restarts)."""
    STORE.set(PLACE_KEY + p.place_id, p.to_json())


def cached_place(place_id: str) -> Optional[OpenPlace]:
    d = STORE.get(PLACE_KEY + place_id)
    if not d:
        return None
    try:
        p = OpenPlace.from_json(d)
    except Exception:
        return None
    return p if _now() - p.fetched_at < CACHE_TTL_S else None


# ---------------------------------------------------------------- hours

def week_from_periods(periods: Optional[List[dict]]) -> Optional[Week]:
    """Google regularOpeningHours.periods -> 7 lists (Mon..Sun) of (start_min, end_min), merged and sorted.
    Google day 0 = Sunday. A period past midnight is split across the two days. One period with no close = 24/7.
    None when Google lists no hours (or nothing usable)."""
    if not periods:
        return None
    days: Dict[int, List[Tuple[int, int]]] = {i: [] for i in range(7)}
    for per in periods:
        if not isinstance(per, dict) or not isinstance(per.get("open"), dict):
            continue
        o = per["open"]
        c = per.get("close")
        if not isinstance(c, dict):
            return [[(0, 1440)] for _ in range(7)]          # open around the clock
        try:
            start = int(o.get("day", 0)) * 1440 + int(o.get("hour", 0)) * 60 + int(o.get("minute", 0))
            end = int(c.get("day", 0)) * 1440 + int(c.get("hour", 0)) * 60 + int(c.get("minute", 0))
        except (TypeError, ValueError):
            continue
        if end <= start:
            end += 7 * 1440                                  # Saturday night -> Sunday morning
        while start < end:
            day0 = start // 1440
            seg_end = min(end, (day0 + 1) * 1440)
            gday = day0 % 7
            days[(gday + 6) % 7].append((start - day0 * 1440, seg_end - day0 * 1440))
            start = seg_end
    week: Week = []
    for i in range(7):
        merged: List[Tuple[int, int]] = []
        for a, b in sorted(days[i]):
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        week.append(merged)
    return week if any(week) else None


def weekday_of(date: str) -> int:
    return datetime.strptime(str(date)[:10], "%Y-%m-%d").weekday()


def pairs_on(place: OpenPlace, date: str) -> List[Tuple[int, int]]:
    return list(place.week[weekday_of(date)])


def visit_minutes(activity_type: Optional[str]) -> int:
    return VISIT_MIN.get(str(activity_type or "").upper(), DEFAULT_VISIT_MIN)


_TIME_RE = re.compile(r"^\s*(\d{1,2})(?:[:.](\d{2}))?\s*([ap])?\.?\s*m?\.?\b", re.IGNORECASE)


def slot_window(time_slot: Optional[str], activity_type: Optional[str]) -> Tuple[int, int, int]:
    """(earliest_start, latest_end, visit_min) for a time slot.
    "09:30 AM" / "9 AM" / "21:00" -> the visit starts then: (t, t + visit). "Morning" / "Afternoon" / "Evening" /
    "Lunch" ... -> any visit-length stretch inside that window. "Flexible", "Anytime", empty, unparseable -> any
    visit-length stretch that day."""
    visit = visit_minutes(activity_type)
    text = str(time_slot or "").strip()
    m = _TIME_RE.match(text)
    if m:
        h, mins, ap = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
        if ap:
            if 1 <= h <= 12 and mins < 60:
                t = (h % 12 + (12 if ap == "p" else 0)) * 60 + mins
                return t, t + visit, visit
        elif h <= 23 and mins < 60 and (m.group(2) is not None):
            t = h * 60 + mins
            return t, t + visit, visit
    low = text.lower()
    for word, (a, b) in WORD_WINDOWS.items():
        if word in low:
            return a, b, visit
    return 0, 1440, visit


def _fits(pairs: List[Tuple[int, int]], lo: int, hi: int, visit: int) -> bool:
    return any(max(a, lo) + visit <= min(b, hi) for a, b in pairs)


def is_open(place: OpenPlace, date: str, time_slot: Optional[str], activity_type: Optional[str]) -> bool:
    """Is there a visit-length stretch inside the slot's window while the place is open that day?
    An exact time past midnight ("11:30 PM", 60 min) needs today's hours to midnight and tomorrow's from 00:00."""
    lo, hi, visit = slot_window(time_slot, activity_type)
    today = pairs_on(place, date)
    if hi <= 1440:
        return _fits(today, lo, hi, visit)
    nxt = (datetime.strptime(str(date)[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    return _fits(today, lo, 1440, 1440 - lo) and _fits(pairs_on(place, nxt), 0, hi - 1440, hi - 1440)


def _hhmm(m: int) -> str:
    return "24:00" if m >= 1440 else f"{m // 60:02d}:{m % 60:02d}"


def hours_text(place: OpenPlace, date: str) -> str:
    pairs = pairs_on(place, date)
    return ", ".join(f"{_hhmm(a)}-{_hhmm(b)}" for a, b in pairs) if pairs else "closed"


def open_at(pool: Iterable[OpenPlace], date: str, time_slot: Optional[str], activity_type: Optional[str],
            exclude_place_ids: Iterable[str] = (), kind: Optional[str] = None) -> List[OpenPlace]:
    """Pool places open at that date and slot, best rated first. kind "food" / "sight" narrows to that kind."""
    skip = {x for x in exclude_place_ids if x}
    out = [p for p in pool if p.place_id not in skip and (kind is None or p.kind == kind)
           and is_open(p, date, time_slot, activity_type)]
    return sorted(out, key=lambda p: -(p.rating or 0))


def kind_for(activity_type: Optional[str]) -> Optional[str]:
    t = str(activity_type or "").upper()
    return "food" if t == "DINING" else "sight" if t in ("SIGHTSEEING", "RELAXATION") else None


# ---------------------------------------------------------------- THE function

def destination_parts(destination: Any) -> Tuple[str, Optional[Tuple[float, float]]]:
    d = destination if isinstance(destination, dict) else {}
    name = str(d.get("name") or d.get("city") or "").strip()
    region = str(d.get("region") or "").strip()
    label = f"{name}, {region}" if region and region.lower() not in name.lower() else name
    try:
        centre = (float(d["latitude"]), float(d["longitude"]))
    except (KeyError, TypeError, ValueError):
        centre = None
    return label, centre


def queries_for(destination: Any, styles: Optional[Iterable[str]]) -> List[str]:
    label, _ = destination_parts(destination)
    out = [q.format(d=label) for q in BASE_QUERIES]
    for s in styles or []:
        q = STYLE_QUERIES.get(str(s or "").upper())
        if q and q.format(d=label) not in out and len(out) < len(BASE_QUERIES) + MAX_STYLE_QUERIES:
            out.append(q.format(d=label))
    return out


def _dest_key(destination: Any) -> str:
    label, centre = destination_parts(destination)
    slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    return f"{slug}:{centre[0]:.2f},{centre[1]:.2f}" if centre else slug


def _query_key(query: str) -> str:
    return hashlib.sha1(query.lower().encode("utf-8")).hexdigest()[:12]


def _default_search(query: str, bias: Optional[Tuple[float, float, float]]) -> List[Dict[str, Any]]:
    from places import _run_sync
    from services.google_maps_service import text_search_places
    return _run_sync(text_search_places(query, bias=bias, with_hours=True, page_size=PAGE_SIZE, strict=True))


def _km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    from math import asin, cos, radians, sin, sqrt
    dlat, dlng = radians(b[0] - a[0]), radians(b[1] - a[1])
    h = sin(dlat / 2) ** 2 + cos(radians(a[0])) * cos(radians(b[0])) * sin(dlng / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))


def place_from_result(r: Dict[str, Any], centre: Optional[Tuple[float, float]] = None) -> Tuple[Optional[OpenPlace], str]:
    """(place, why): why = ok | no_hours | closed | far | bad. Only Google's own values are used."""
    from places import in_india
    pid = r.get("place_id") or r.get("id")
    try:
        lat, lng = float(r["latitude"]), float(r["longitude"])
    except (KeyError, TypeError, ValueError):
        return None, "bad"
    if not pid or not r.get("name") or not in_india(lat, lng):
        return None, "bad"
    if centre is not None and _km(centre, (lat, lng)) > POOL_RADIUS_KM:
        return None, "far"
    if str(r.get("business_status") or "").upper() in CLOSED_STATUSES:
        return None, "closed"
    week = week_from_periods(r.get("periods"))
    if week is None:
        return None, "no_hours"
    rating = r.get("rating") if isinstance(r.get("rating"), (int, float)) else None
    return OpenPlace(ref=ref_of(pid), place_id=pid, name=str(r["name"]), lat=lat, lng=lng,
                     types=[t for t in (r.get("types") or []) if isinstance(t, str)], rating=rating, week=week,
                     fetched_at=_now()), "ok"


def get_places_with_hours(destination: Any, styles: Optional[Iterable[str]] = None, *,
                          search_fn: Optional[Callable] = None,
                          time_limit_s: float = TIME_LIMIT_S) -> List[OpenPlace]:
    """THE function: places near the destination, each with its weekly open hours, from the 5-day cache; only the
    queries that are missing or stale go to Google (in parallel, time_limit_s for all of them). Best rated first.
    Raises PlacesUnavailable when Google is needed and can't be reached. [] when Google answered but nothing
    usable is near (the caller treats that as an error too)."""
    started = time.perf_counter()
    label, centre = destination_parts(destination)
    if not label:
        return []
    search = search_fn or _default_search
    bias = (centre[0], centre[1], BIAS_RADIUS_M) if centre else None
    dkey = _dest_key(destination)
    queries = queries_for(destination, styles)
    pool: Dict[str, OpenPlace] = {}
    stale: List[str] = []
    for q in queries:
        entry = STORE.get(f"{QUERY_KEY}{dkey}:{_query_key(q)}")
        if not entry or _now() - float(entry.get("fetched_at") or 0) >= float(entry.get("ttl") or CACHE_TTL_S):
            stale.append(q)
            continue
        got = [cached_place(pid) for pid in entry.get("ids") or []]
        if any(p is None for p in got):
            stale.append(q)                                  # a listed place expired: refresh this query
            continue
        for p in got:
            pool.setdefault(p.place_id, p)

    counts = {"upserted": 0, "no_hours": 0, "closed": 0, "far": 0}
    if stale:
        pool_x = ThreadPoolExecutor(max_workers=min(4, len(stale)))
        try:
            futures = {pool_x.submit(search, q, bias): q for q in stale}
            done, pending = wait(futures, timeout=time_limit_s)
            if pending:
                for f in pending:
                    f.cancel()
                raise PlacesUnavailable("time_limit")
            results: Dict[str, List[Dict[str, Any]]] = {}
            for f in done:
                try:
                    results[futures[f]] = list(f.result() or [])
                except Exception as err:            # quota / paused / unreachable / anything: Google not usable
                    raise PlacesUnavailable(type(err).__name__) from err
        finally:
            pool_x.shutdown(wait=False, cancel_futures=True)
        for q in stale:
            ids: List[str] = []
            for r in results.get(q, []):
                p, why = place_from_result(r, centre)
                if p is None:
                    if why in counts:
                        counts[why] += 1
                    continue
                upsert_place(p)
                counts["upserted"] += 1
                ids.append(p.place_id)
                pool[p.place_id] = p
            ttl = CACHE_TTL_S if ids else EMPTY_TTL_S     # nothing usable: asked again after an hour
            STORE.set(f"{QUERY_KEY}{dkey}:{_query_key(q)}", {"ids": ids, "fetched_at": _now(), "ttl": ttl}, ttl)

    out = sorted(pool.values(), key=lambda p: (-(p.rating or 0), p.name))
    print(f"[OPEN PLACES] queries={len(queries)} fresh={len(queries) - len(stale)} fetched={len(stale)} "
          f"upserted={counts['upserted']} no_hours={counts['no_hours']} closed={counts['closed']} far={counts['far']} "
          f"pool={len(out)} google_calls={len(stale)} ms={int((time.perf_counter() - started) * 1000)}", flush=True)
    return out


def prefetch(destination: Any, styles: Optional[Iterable[str]] = None, **kw) -> List[OpenPlace]:
    """At submit (trip_lifecycle): fills the cache so the worker reads it. Same as get_places_with_hours."""
    return get_places_with_hours(destination, styles, **kw)


def trip_styles(trip) -> List[str]:
    snap = getattr(trip, "preferences_snapshot", None) or {}
    styles = snap.get("travelStyles") if isinstance(snap, dict) else None
    return [str(s) for s in styles] if isinstance(styles, list) else []


def trip_pool(trip, **kw) -> List[OpenPlace]:
    return get_places_with_hours(getattr(trip, "destination", None), trip_styles(trip), **kw)


def trip_dates(start_date: str, total_days: int) -> List[str]:
    start = datetime.strptime(str(start_date)[:10], "%Y-%m-%d")
    return [(start + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(max(1, int(total_days or 1)))]


# ---------------------------------------------------------------- the prompt block

def _week_on_dates(p: OpenPlace, dates: List[str]) -> str:
    texts = [hours_text(p, d) for d in dates]
    if len(set(texts)) == 1:
        return f"every trip day {texts[0]}"
    return " · ".join(f"D{i + 1} {DAY_NAMES[weekday_of(d)]} {t}" for i, (d, t) in enumerate(zip(dates, texts)))


def prompt_places(pool: List[OpenPlace], dates: List[str], limit: int = MAX_PROMPT_PLACES) -> List[OpenPlace]:
    """At most `limit` places, best rated, sights and food mixed (about two sights per food place); places closed
    on every trip day are left out."""
    usable = [p for p in pool if any(pairs_on(p, d) for d in dates)]
    sights = [p for p in usable if p.kind == "sight"]
    food = [p for p in usable if p.kind == "food"]
    n_food = min(len(food), max(limit // 3, limit - len(sights)))
    return (sights[:limit - n_food] + food[:n_food])[:limit]


def pool_prompt_block(pool: List[OpenPlace], dates: List[str]) -> str:
    lines = [f"{p.ref} | {p.name} | {p.kind} | {p.rating if p.rating is not None else '-'} | {_week_on_dates(p, dates)}"
             for p in prompt_places(pool, dates)]
    return "\n".join(lines)


# ---------------------------------------------------------------- swaps

def _find_in_pool(pool: List[OpenPlace], rep: Dict[str, Any]) -> Optional[OpenPlace]:
    pid = str(rep.get("placeId") or rep.get("place_id") or "").strip()
    ref = str(rep.get("placeRef") or "").strip()
    for p in pool:
        if (pid and p.place_id == pid) or (ref and p.ref == ref):
            return p
    name = str(rep.get("name") or rep.get("title") or "").strip()
    if not name:
        return None
    import plan_card_itinerary as PCI
    scored = [(PCI.name_score(name, p.name), p) for p in pool]
    scored = [s for s in scored if s[0] >= PCI.NAME_MATCH_MIN]
    return max(scored, key=lambda s: s[0])[1] if scored else None


def fetch_place(place_id: str) -> Optional[OpenPlace]:
    """One Place Details call for a place outside the pool; the result goes into the place cache (T3).
    None: no such place, or no hours / closed on Google. Raises PlacesUnavailable."""
    from places import _run_sync
    from services.google_maps_service import get_place_hours
    try:
        r = _run_sync(get_place_hours(place_id))
    except Exception as err:
        raise PlacesUnavailable(type(err).__name__) from err
    if not r:
        return None
    p, _why = place_from_result(r)
    if p is not None:
        upsert_place(p)
    return p


def resolve_swap_target(trip, rep: Dict[str, Any], pool: Optional[List[OpenPlace]] = None,
                        resolve_fn: Optional[Callable] = None, fetch_fn: Optional[Callable] = None) -> OpenPlace:
    """The place a swap would put in: the pool's (by placeId / placeRef / name), else the place cache, else one
    Google look-up by name (plan_card_itinerary.resolve) plus one Place Details call. Raises PlaceClosed
    (NOT_FOUND / NO_HOURS) or PlacesUnavailable."""
    pool = pool if pool is not None else trip_pool(trip)
    hit = _find_in_pool(pool, rep)
    if hit is not None:
        return hit
    pid = str(rep.get("placeId") or rep.get("place_id") or "").strip()
    if not pid:
        name = str(rep.get("name") or rep.get("title") or "").strip()
        if not name:
            raise PlaceClosed("NOT_FOUND", "This place couldn't be found on Google.")
        import plan_card_itinerary as PCI
        label, centre = destination_parts(getattr(trip, "destination", None))
        place, why = (resolve_fn or PCI.resolve)(name, label, None, centre, radius_km=POOL_RADIUS_KM)
        if why == "unavailable" or why.startswith("error:"):
            raise PlacesUnavailable(why)
        if place is None or not place.get("place_id"):
            raise PlaceClosed("NOT_FOUND", "This place couldn't be found on Google near your trip.")
        pid = place["place_id"]
    got = cached_place(pid) or (fetch_fn or fetch_place)(pid)
    if got is None:
        raise PlaceClosed("NO_HOURS", "Google doesn't list opening hours for this place, so it can't be planned.")
    return got


def require_open_at_slot(trip, date: str, time_slot: Optional[str], activity_type: Optional[str],
                         rep: Dict[str, Any], pool: Optional[List[OpenPlace]] = None, **kw) -> OpenPlace:
    """The swap target, checked: open at that date and slot, else PlaceClosed("PLACE_CLOSED", ..., hours)."""
    place = resolve_swap_target(trip, rep, pool, **kw)
    if not is_open(place, date, time_slot, activity_type):
        hours = hours_text(place, date)
        raise PlaceClosed("PLACE_CLOSED",
                          f"{place.name} is closed at {time_slot or 'that time'} on {DAY_NAMES[weekday_of(date)]} "
                          f"(open {hours}).", hours)
    return place


# ---------------------------------------------------------------- swaps (every path: REST, concierge, WS)

def _norm_name(text: Any) -> str:
    return " ".join(str(text or "").lower().split())


def swap_changes_place(activity, rep: Dict[str, Any]) -> bool:
    """True when the swap puts a different place in (a new placeId / placeRef, or a new name / location). A swap that
    only toggles isConfirmed or edits the cost keeps the place, so it is not checked."""
    pid = str(rep.get("placeId") or rep.get("place_id") or "").strip()
    if pid and pid != (getattr(activity, "place_id", None) or ""):
        return True
    if str(rep.get("placeRef") or "").strip() and not pid:
        return True
    for key, current in (("name", "title"), ("title", "title"), ("locationName", "location_name"),
                         ("location", "location_name"), ("location_name", "location_name")):
        new = rep.get(key)
        if isinstance(new, str) and new.strip() and _norm_name(new) != _norm_name(getattr(activity, current, None)):
            return True
    return False


def swap_is_venue(activity, rep: Dict[str, Any], dest_name: str) -> bool:
    """A real venue (place_verify.venue_of): a generic line ("Rest at the hotel") or TRANSIT has no hours to check."""
    from types import SimpleNamespace
    import place_verify
    probe = SimpleNamespace(
        activityType=rep.get("activityType") or getattr(activity, "activity_type", None), planSlot=None,
        title=rep.get("name") or rep.get("title") or getattr(activity, "title", None),
        locationName=rep.get("locationName") or rep.get("location") or rep.get("location_name"))
    return place_verify.venue_of(probe, dest_name) is not None


def guard_swap(trip, activity, date: Optional[str], rep: Dict[str, Any], **kw) -> Optional[OpenPlace]:
    """The check every swap path runs before saving (PLAN.md T4). None = nothing to check (hours off, the place is
    unchanged, a generic line, or no date). Else the Google place, open at the activity's own slot (or the one sent).
    Raises PlaceClosed (409) or PlacesUnavailable (503)."""
    if not enabled() or not rep or not date or not swap_changes_place(activity, rep):
        return None
    label, _centre = destination_parts(getattr(trip, "destination", None))
    if not swap_is_venue(activity, rep, label):
        return None
    slot = rep.get("timeSlot") or rep.get("time_slot") or rep.get("startTime") or getattr(activity, "time_slot", None)
    kind = rep.get("activityType") or getattr(activity, "activity_type", None)
    return require_open_at_slot(trip, date, slot, kind, rep, **kw)


def apply_place(activity, place: Optional[OpenPlace], changed: bool = False) -> None:
    """Writes the checked Google place onto the activity row (place_id, coordinates, verified, open). No checked place
    but the place changed (hours off, a generic line): the old place's id and labels no longer apply, so they go."""
    if place is None:
        if changed:
            activity.place_id = activity.verify_status = activity.hours_status = None
        return
    activity.place_id = place.place_id
    activity.latitude, activity.longitude = place.lat, place.lng
    activity.verify_status = "verified"
    activity.hours_status = "open"


def swap_options(trip, activity, date: Optional[str], taken_place_ids: Iterable[str] = (),
                 limit: Optional[int] = None) -> List[OpenPlace]:
    """Pool places open at this activity's date and slot, same kind (food / sight), not in the trip, best rated first.
    Raises PlacesUnavailable."""
    if not date:
        return []
    pool = trip_pool(trip)
    kind = kind_for(getattr(activity, "activity_type", None))
    found = open_at(pool, date, getattr(activity, "time_slot", None), getattr(activity, "activity_type", None),
                    exclude_place_ids=taken_place_ids, kind=kind)
    return found[:limit] if limit else found
