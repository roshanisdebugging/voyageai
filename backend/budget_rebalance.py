"""
Budget AI: fit an already-generated trip to a new budget (lower or higher), by replacing or removing activities.

The model only PROPOSES places. This module decides everything that has to be correct:
  which activities may change (lock rules), the real cost change of each (from the saved cost, never the model's maths),
  whether a replacement exists on Google and lies inside the trip's area, and which changes get picked to reach the target.

Direction (planned = sum of the known activity costs, the same number the itinerary page's budget strip shows):
  CUT      planned > budget  -> cheaper replacements and removals, as many as it takes to reach the budget (when the
                                model's ideas fall short, the server removes the priciest remaining stops itself)
  UPGRADE  planned < budget  -> dearer replacements that together stay within the budget (any headroom, no threshold)
  FITS     planned == budget, or nothing in the trip can change (no model call)

Flow (the app dialog and voice share it):
  propose()  -> proposal stored in Redis (15 min) with a fingerprint of the rows it touches
  apply()    -> one transaction: the budget and the chosen changes; an undo snapshot is stored in Redis (24 h)
  undo()     -> puts the changed / removed rows (same ids) and the old budget back; refused if they were edited since
Applied changes live in the database (itinerary_activities, trips.budget_json). Redis only holds the preview and the
undo snapshot: a Redis restart never loses an applied change, it only loses the Undo button.

Never changed: done, confirmed or booked activities, transit legs, days before today, a trip made from a checked plan
(a pilgrimage card), activities with an unknown cost, and (cut) free ones. Days and dates never change; nothing is added.
Logs: ids, counts and class names only; never place names or the traveller's words.
"""
from __future__ import annotations

import json
import logging
import re
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import asdict, dataclass
from datetime import date
from typing import Any, Callable, Dict, Iterable, List, Literal, Optional, Tuple

from sqlalchemy.orm import Session

from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel

log = logging.getLogger("budget_rebalance")

Direction = Literal["CUT", "UPGRADE", "FITS"]
CUT, UPGRADE, FITS = "CUT", "UPGRADE", "FITS"
REPLACE, REMOVE = "REPLACE", "REMOVE"

PROPOSAL_TTL_S = 900
UNDO_TTL_S = 86_400
MAX_OPTIONS_PER_ACTIVITY = 4   # alternatives tried per activity (the first that passes every check is kept)
MAX_GOOGLE_CALLS = 12      # cost and latency cap only: replacements past it are kept, marked unchecked
MAX_AI_ACTIVITIES = 40     # the model is shown at most this many changeable activities (largest cost first)
LOOKUP_TIME_LIMIT_S = 15.0
LOOKUP_WORKERS = 4
REMOVE_SCORE = 0.8         # at similar savings a replacement is preferred to a removal (keeps the experience)
MAX_COST_INR = 10_000_000
MAX_OPTIONS_SHOWN = 8      # open pool places offered to the model per changeable activity (PLAN.md T4)

_PROPOSAL_KEY = "budget_rebalance:proposal:{user}:{trip}:{pid}"
_UNDO_KEY = "budget_rebalance:undo:{user}:{trip}:{uid}"
_LAST_UNDO_KEY = "budget_rebalance:last_undo:{user}:{trip}"


class StaleProposal(ValueError):
    """The itinerary changed after the preview was made (HTTP 409)."""


class ProposalExpired(ValueError):
    """The preview or undo snapshot is gone, used already, or not this user's (HTTP 410)."""


class RebalanceUnavailable(ValueError):
    """The model could not suggest changes; the message is safe to show."""


# ---------------------------------------------------------------- data

@dataclass
class ActivityRow:
    id: str
    day_id: str
    day_number: int
    date: str
    time_slot: str
    title: str
    description: Optional[str]
    activity_type: str
    location_name: Optional[str]
    lat: Optional[float]
    lng: Optional[float]
    cost: Optional[int]                # None = unknown (never guessed, never counted)
    place_id: Optional[str]
    verify_status: Optional[str]
    is_done: bool
    is_confirmed: bool
    booked: bool
    base_lock: Optional[str]           # why it can never change, whatever the direction


@dataclass
class Change:
    id: str
    kind: str                          # REPLACE | REMOVE
    activity_id: str
    day_number: int
    date: str
    time_slot: str
    before: Dict[str, Any]             # {title, locationName, cost}
    after: Optional[Dict[str, Any]]    # REPLACE: {title, description, locationName, cost, verifyStatus, hoursStatus, placeId, latitude, longitude}
    delta: int                         # new total minus old total for this activity (negative = saves)
    reason: str
    rank: int = 0                      # the model's order: its own idea of the best first
    recommended: bool = False

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d.pop("rank", None)
        d["dayNumber"], d["activityId"], d["timeSlot"] = d.pop("day_number"), d.pop("activity_id"), d.pop("time_slot")
        return d

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Change":
        return Change(id=d["id"], kind=d["kind"], activity_id=d["activityId"], day_number=int(d["dayNumber"]),
                      date=d.get("date") or "", time_slot=d.get("timeSlot") or "", before=d["before"], after=d.get("after"),
                      delta=int(d["delta"]), reason=d.get("reason") or "", recommended=bool(d.get("recommended")))


def today_in_india() -> date:
    from trip_lifecycle import today_ist       # the app's one definition of "today"
    return today_ist()


# ---------------------------------------------------------------- reading the trip

def _trip_is_checked_plan(trip) -> bool:
    """A trip made from a checked plan (pilgrimage card): its stops are copied exactly and are not ours to swap."""
    try:
        return bool((trip.preferences_snapshot or {}).get("planCard"))
    except Exception:
        return False


def load_rows(db: Session, trip, today: Optional[date] = None) -> List[ActivityRow]:
    """Every activity of the trip's itinerary, in day then time order, with the reason it can never change (or None)."""
    today = today or today_in_india()
    itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip.id).first()
    if not itin:
        raise ValueError("Itinerary not found for trip")
    checked_plan = _trip_is_checked_plan(trip)
    rows: List[ActivityRow] = []
    days = (db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id)
            .order_by(ItineraryDayModel.day_number).all())
    for d in days:
        past = bool(d.date) and str(d.date)[:10] < today.isoformat()
        for a in db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == d.id).all():
            reason = None
            if checked_plan:
                reason = "checked_plan"
            elif a.is_done:
                reason = "done"
            elif a.is_confirmed or a.booking_reference_id:
                reason = "booked"
            elif str(a.activity_type or "").upper() == "TRANSIT":
                reason = "transit"
            elif past:
                reason = "past_day"
            elif a.estimated_cost_inr is None:
                reason = "unknown_cost"
            rows.append(ActivityRow(
                id=a.id, day_id=d.id, day_number=d.day_number, date=str(d.date or ""), time_slot=a.time_slot or "",
                title=a.title or "", description=a.description, activity_type=str(a.activity_type or ""),
                location_name=a.location_name, lat=a.latitude, lng=a.longitude, cost=a.estimated_cost_inr,
                place_id=a.place_id, verify_status=a.verify_status, is_done=bool(a.is_done),
                is_confirmed=bool(a.is_confirmed), booked=bool(a.booking_reference_id), base_lock=reason))
    return rows


def planned_cost(rows: Iterable[ActivityRow]) -> int:
    """The sum of the known costs: what the itinerary page's budget strip calls Planned."""
    return sum(r.cost for r in rows if r.cost is not None and r.cost >= 0)


def lock_reason(row: ActivityRow, direction: str, focused: bool) -> Optional[str]:
    """Why this activity may not change for this direction, or None."""
    if row.base_lock:
        return row.base_lock
    cost = row.cost or 0
    if direction == CUT and cost <= 0:
        return "free"                    # nothing to save
    if direction == UPGRADE and focused and cost <= 0:
        return "placeholder"             # a work / event trip's stay, event and work blocks are all ₹0 and not ours to upgrade
    return None


def classify(planned: int, budget: int, changeable: int = 1) -> str:
    if changeable <= 0 or planned == budget:
        return FITS
    return CUT if planned > budget else UPGRADE


def fingerprint(rows: Dict[str, ActivityRow], ids: Iterable[str]) -> str:
    """Hash of the fields the changes depend on, for the given activities (a missing one counts as 'gone')."""
    import hashlib
    parts = []
    for i in sorted(set(ids)):
        r = rows.get(i)
        parts.append([i, None] if r is None else
                     [i, r.title, r.description, r.time_slot, r.location_name, r.lat, r.lng, r.cost, r.place_id,
                      r.verify_status, r.is_done, r.is_confirmed, r.booked])
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:24]


# ---------------------------------------------------------------- asking the model

def _norm(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _num(v: Any) -> Optional[float]:
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return n if n == n and n not in (float("inf"), float("-inf")) else None


def open_options(row: "ActivityRow", pool: List[Any], taken_place_ids: Iterable[str]) -> List[Dict[str, Any]]:
    """Pool places open at this activity's date and time (same kind: food for a meal, a sight otherwise), not
    already in the trip, best rated first: the only places the model may put in its place (PLAN.md T4)."""
    import open_places
    if not row.date:
        return []
    kind = open_places.kind_for(row.activity_type)
    found = open_places.open_at(pool, row.date, row.time_slot, row.activity_type, exclude_place_ids=taken_place_ids,
                                kind=kind)
    return [{"ref": p.ref, "name": p.name, "rating": p.rating} for p in found[:MAX_OPTIONS_SHOWN]]


def build_ai_context(trip, rows: List[ActivityRow], direction: str, planned: int, budget: int, focused: bool,
                     today: Optional[date] = None, *, travel: int = 0, reserve: int = 0,
                     pool: Optional[List[Any]] = None) -> Dict[str, Any]:
    """planned: the plan's cost (activities + travel). travel: the fixed travel part of it. reserve: kept for stays and
    meals, so an upgrade only uses budget - reserve. pool (opening hours on): each activity also lists `options`, the
    pool places open at its date and time; a replacement must be one of them."""
    dest = trip.destination if isinstance(trip.destination, dict) else {}
    try:
        styles = (trip.preferences_snapshot or {}).get("travelStyles") or []
    except Exception:
        styles = []
    changeable = [r for r in rows if lock_reason(r, direction, focused) is None]
    changeable.sort(key=lambda r: -(r.cost or 0))
    target = budget - reserve if direction == UPGRADE else budget
    taken = {r.place_id for r in rows if r.place_id}
    acts = [{"id": r.id, "day": r.day_number, "date": r.date, "timeSlot": r.time_slot, "title": r.title,
             "locationName": r.location_name, "cost": r.cost or 0, "type": r.activity_type,
             "latitude": round(r.lat, 5) if r.lat is not None else None,
             "longitude": round(r.lng, 5) if r.lng is not None else None}
            for r in changeable[:MAX_AI_ACTIVITIES]]
    if pool is not None:
        by_id = {r.id: r for r in changeable}
        for a in acts:
            a["options"] = open_options(by_id[a["id"]], pool, taken)
    return {
        "direction": direction,
        "gap": abs(planned - target),
        "newBudget": budget,
        "planned": planned - travel,   # the activities alone
        "travel": travel,
        "reserve": reserve if direction == UPGRADE else 0,
        "destination": str(dest.get("name") or trip.title or "")[:120],
        "travelers": max(1, len(trip.travelers or [])),
        # A focused (business / event / other) trip: no style, and the traveller's own words are never sent.
        "travelStyle": "" if focused else ", ".join(str(s) for s in styles)[:120],
        "purpose": str(getattr(trip, "purpose_type", None) or "leisure"),
        "activities": acts,
        "hoursChecked": pool is not None,
    }


# ---------------------------------------------------------------- checking what the model proposed

def validate_candidates(raw: Any, rows: Dict[str, ActivityRow], trip, direction: str, *,
                        search_fn: Optional[Callable] = None, verify: bool = True, focused: bool = False,
                        max_lookups: int = MAX_GOOGLE_CALLS, pool: Optional[List[Any]] = None,
                        hours_down: bool = False) -> List[Change]:
    """Candidates the model proposed -> the ones that are safe to show. Each failed check drops that candidate only.
    Costs of the old activity come from the database; the delta is never the model's own subtraction.
    Opening hours (PLAN.md T4), when pool is given: a replacement must be a pool place (placeRef, else its name)
    that is open at the replaced activity's date and time and not already in the trip; it takes Google's place_id
    and coordinates and no other look-up is made. hours_down (Google unreachable): no replacement is shown at all,
    since its hours can't be checked; removals still are."""
    from trip_area import PlaceOutsideTripArea, require_place_in_trip_area
    if not isinstance(raw, list):
        return []
    taken_titles = {_norm(r.title) for r in rows.values()}
    per_activity: Dict[str, int] = {}                      # several options per activity are fine; the first one that survives wins
    prelim: List[Tuple[int, ActivityRow, str, Dict[str, Any], str]] = []
    for rank, cand in enumerate(raw):
        if not isinstance(cand, dict):
            continue
        row = rows.get(str(cand.get("activityId") or ""))
        kind = str(cand.get("kind") or cand.get("type") or "").upper()
        kind = REPLACE if kind in (REPLACE, "REPLACE_ACTIVITY") else REMOVE if kind in (REMOVE, "REMOVE_ACTIVITY") else ""
        if row is None or not kind or per_activity.get(row.id, 0) >= MAX_OPTIONS_PER_ACTIVITY or lock_reason(row, direction, focused):
            continue
        reason = str(cand.get("reason") or "").strip()[:240]
        if kind == REMOVE:
            if direction != CUT or (row.cost or 0) <= 0:
                continue
            per_activity[row.id] = per_activity.get(row.id, 0) + 1
            prelim.append((rank, row, kind, {}, reason))
            continue
        rep = cand.get("replacement")
        name = str(rep.get("name") or "").strip()[:200] if isinstance(rep, dict) else ""
        cost = _num(rep.get("estimatedCost")) if isinstance(rep, dict) else None
        if not name or cost is None or not 0 <= cost <= MAX_COST_INR:
            continue
        cost = int(round(cost))
        old = row.cost or 0
        if (direction == CUT and cost >= old) or (direction == UPGRADE and cost <= old):
            continue                                       # the wrong way: not a saving / not an upgrade
        norm = _norm(name)
        if not norm or any(norm == t or (len(norm) >= 5 and len(t) >= 5 and (norm in t or t in norm)) for t in taken_titles):
            continue                                       # already in the trip (or the same place as the one it replaces)
        per_activity[row.id] = per_activity.get(row.id, 0) + 1
        clean: Dict[str, Any] = {"title": name, "cost": cost,
                                 "description": str(rep.get("description") or "").strip()[:500] or None,
                                 "locationName": str(rep.get("locationName") or "").strip()[:200] or name}
        lat, lng = _num(rep.get("latitude")), _num(rep.get("longitude"))
        clean["latitude"], clean["longitude"] = (lat, lng) if lat is not None and lng is not None else (None, None)
        prelim.append((rank, row, kind, clean, reason))

    if hours_down:
        prelim = [p for p in prelim if p[2] != REPLACE]
    hours_hit: Dict[int, Any] = {}
    if pool is not None:
        import open_places
        taken_ids = {r.place_id for r in rows.values() if r.place_id}
        kept = []
        for i, (rank, row, kind, clean, reason) in enumerate(prelim):
            if kind == REPLACE:
                rep = raw[rank].get("replacement") if isinstance(raw[rank], dict) else None
                place = open_places._find_in_pool(pool, {"placeRef": (rep or {}).get("placeRef"), "name": clean["title"]})
                if place is None or place.place_id in taken_ids or \
                        not open_places.is_open(place, row.date, row.time_slot, row.activity_type):
                    continue                               # not a pool place, already in the trip, or closed then
                clean["title"] = clean["locationName"] = place.name
                hours_hit[len(kept)] = place
            kept.append((rank, row, kind, clean, reason))
        prelim = kept

    # One Google look-up per replacement, at most max_lookups, in parallel with a time limit. Not found = dropped;
    # Google unavailable / limit reached / too slow = kept and marked unchecked.
    found: Dict[int, Tuple[Optional[Dict[str, Any]], str]] = {}
    if verify and pool is None:
        import plan_card_itinerary as PCI
        from place_verify import VERIFY_RADIUS_KM
        dest = trip.destination if isinstance(trip.destination, dict) else {}
        city = str(dest.get("city") or dest.get("name") or trip.title or "")
        left = {"n": max_lookups}

        def counted_search(query: str):
            left["n"] -= 1
            if left["n"] < 0:
                raise RuntimeError("cap")
            return (search_fn or PCI._default_search)(query)

        centre = PCI.destination_centre(trip, city, counted_search)

        def look(i: int):
            _, _, _, clean, _ = prelim[i]
            return i, PCI.resolve(clean["title"], city, counted_search, centre, radius_km=VERIFY_RADIUS_KM)

        todo = [i for i, p in enumerate(prelim) if p[2] == REPLACE]
        executor = ThreadPoolExecutor(max_workers=LOOKUP_WORKERS)
        try:
            futures = [executor.submit(look, i) for i in todo]
            done, pending = wait(futures, timeout=LOOKUP_TIME_LIMIT_S)
            for f in pending:
                f.cancel()
            for f in done:
                try:
                    i, res = f.result()
                    found[i] = res
                except Exception:
                    pass
        finally:
            executor.shutdown(wait=False, cancel_futures=True)

    out: List[Change] = []
    chosen_acts: set = set()
    chosen_names: set = set()
    for i, (rank, row, kind, clean, reason) in enumerate(prelim):
        if row.id in chosen_acts:
            continue
        before = {"title": row.title, "locationName": row.location_name, "cost": row.cost or 0}
        base = dict(id="", kind=kind, activity_id=row.id, day_number=row.day_number, date=row.date,
                    time_slot=row.time_slot, before=before, rank=rank)
        if kind == REMOVE:
            chosen_acts.add(row.id)
            out.append(Change(after=None, delta=-(row.cost or 0),
                              reason=reason or "A paid stop that can be skipped.", **base))
            continue
        status: Optional[str] = None
        hours: Optional[str] = None
        lat, lng, place_id = clean["latitude"], clean["longitude"], None
        if i in hours_hit:
            place = hours_hit[i]
            lat, lng, place_id, status, hours = place.lat, place.lng, place.place_id, "verified", "open"
        elif verify and pool is None:
            place, why = found.get(i, (None, "unchecked"))
            if place is not None and why == "ok":
                lat, lng, place_id, status = place["latitude"], place["longitude"], place.get("place_id"), "verified"
            elif why in ("no_results", "outside_radius", "no_name_match"):
                continue                                   # Google does not know it near here: dropped
            # anything else (unavailable, limit reached, too slow): kept with the model's coordinates, unchecked
        else:
            lat, lng = (lat, lng) if lat is not None else (row.lat, row.lng)   # mock data: same area as the old stop
        if lat is not None and lng is not None:
            try:
                require_place_in_trip_area(trip, lat, lng)
            except PlaceOutsideTripArea:
                continue
        name_key = _norm(clean["title"])
        if name_key in chosen_names:
            continue                                       # two changes may not add the same place
        chosen_acts.add(row.id)
        chosen_names.add(name_key)
        after = {**clean, "latitude": lat, "longitude": lng, "placeId": place_id, "verifyStatus": status,
                 "hoursStatus": hours}
        out.append(Change(after=after, delta=clean["cost"] - (row.cost or 0),
                          reason=reason or "A better fit for the new budget.", **base))
    for n, c in enumerate(out):
        c.id = f"c{n + 1}"
    return out


# ---------------------------------------------------------------- picking

def day_counts(rows: Iterable[ActivityRow]) -> Dict[int, int]:
    """Activities per day number: a removal never takes a day's last one."""
    counts: Dict[int, int] = {}
    for r in rows:
        counts[r.day_number] = counts.get(r.day_number, 0) + 1
    return counts


def select_changes(changes: List[Change], planned: int, budget: int, direction: str,
                   per_day: Optional[Dict[int, int]] = None) -> Tuple[List[Change], int, bool]:
    """Marks `recommended` on the changes to pick. Returns (changes, planned_after, reaches_target).
    CUT: the smallest single change that closes the gap on its own (a replacement before a removal), so a small gap
    never costs the traveller their biggest stop; otherwise biggest savings first (a replacement counts a little more
    than a removal), until the gap is closed, then any change that wasn't needed is taken off again. A removal that
    would leave a day empty is never picked (per_day: activities per day number). UPGRADE: the model's order, while
    the total stays within the budget."""
    for c in changes:
        c.recommended = False
    if direction == CUT:
        gap = planned - budget
        left = dict(per_day) if per_day is not None else None

        def take(c: Change) -> bool:
            if c.kind != REMOVE or left is None:
                return True
            if left.get(c.day_number, 0) <= 1:
                return False
            left[c.day_number] -= 1
            return True

        picked: List[Change] = []
        saved = 0
        closers = sorted((c for c in changes if -c.delta >= gap), key=lambda c: (c.kind == REMOVE, -c.delta, c.rank))
        for c in closers:
            if take(c):
                picked, saved = [c], -c.delta
                break
        # delta is negative for a saving, so the most negative (weighted) comes first
        order = sorted(changes, key=lambda c: (c.delta * (1.0 if c.kind == REPLACE else REMOVE_SCORE), c.rank))
        for c in order if not picked else []:
            if saved >= gap:
                break
            if take(c):
                picked.append(c)
                saved += -c.delta
        if saved >= gap:
            for c in sorted(picked, key=lambda c: -c.delta):   # smallest saving first
                if saved - (-c.delta) >= gap:
                    picked.remove(c)
                    saved -= -c.delta
        for c in picked:
            c.recommended = True
        return changes, planned - saved, saved >= gap
    if direction == UPGRADE:
        room = budget - planned
        added = 0
        for c in sorted(changes, key=lambda c: c.rank):
            if c.delta > 0 and added + c.delta <= room:
                c.recommended = True
                added += c.delta
        return changes, planned + added, True
    return changes, planned, planned <= budget


FIT_REASON = "Removed so the plan fits the budget."
FIT_SWAP_REASON = "Removed so the plan fits the budget (a cheaper swap wasn't enough)."


def add_removals_to_reach(changes: List[Change], rows: List[ActivityRow], planned: int, budget: int,
                          focused: bool) -> List[Change]:
    """CUT, when the model's ideas can't close the gap: the server adds what's missing, so the plan reaches the budget
    whenever the activities that may change allow it. No limit on how many.
      1. a removal for each changeable paid activity the model left alone, most expensive first;
      2. still short: swaps become removals, the dearest replacement first.
    Only until the gap is covered; select_changes then picks the final set (and drops anything not needed)."""
    gap = planned - budget
    saving = -sum(c.delta for c in changes if c.delta < 0)
    covered = {c.activity_id for c in changes}
    rank = max((c.rank for c in changes), default=-1) + 1
    # A day always keeps one activity: count what each day keeps after the removals already proposed.
    left = day_counts(rows)
    for c in changes:
        if c.kind == REMOVE:
            left[c.day_number] = left.get(c.day_number, 0) - 1
    extra = [r for r in rows if r.id not in covered and lock_reason(r, CUT, focused) is None and (r.cost or 0) > 0]
    for r in sorted(extra, key=lambda r: -(r.cost or 0)):
        if saving >= gap:
            break
        if left.get(r.day_number, 0) <= 1:
            continue
        left[r.day_number] -= 1
        changes.append(Change(id="", kind=REMOVE, activity_id=r.id, day_number=r.day_number, date=r.date,
                              time_slot=r.time_slot, before={"title": r.title, "locationName": r.location_name, "cost": r.cost or 0},
                              after=None, delta=-(r.cost or 0), reason=FIT_REASON, rank=rank))
        rank += 1
        saving += r.cost or 0
    for c in sorted((c for c in changes if c.kind == REPLACE), key=lambda c: -int((c.after or {}).get("cost") or 0)):
        if saving >= gap:
            break
        kept = int((c.after or {}).get("cost") or 0)
        if kept <= 0 or left.get(c.day_number, 0) <= 1:
            continue
        left[c.day_number] -= 1
        c.kind, c.after, c.delta, c.reason = REMOVE, None, -int(c.before.get("cost") or 0), FIT_SWAP_REASON
        saving += kept
    for n, c in enumerate(changes):
        c.id = f"c{n + 1}"
    return changes


# ---------------------------------------------------------------- propose

def propose_changes(db: Session, trip_id: str, amount: Any, *, ai=None, search_fn: Optional[Callable] = None,
                    today: Optional[date] = None, trip=None) -> Dict[str, Any]:
    """The whole proposal for a new budget, without touching Redis or saving anything."""
    from models_trip import TripModel
    trip = trip or db.query(TripModel).filter(TripModel.id == trip_id).first()
    if not trip:
        raise ValueError("Trip not found")
    budget = _num(amount)
    from trip_lifecycle import MAX_BUDGET_INR, MIN_BUDGET_INR
    if budget is None or not MIN_BUDGET_INR <= budget <= MAX_BUDGET_INR:
        raise ValueError(f"Budget must be between {MIN_BUDGET_INR} and {MAX_BUDGET_INR} rupees")
    budget = int(round(budget))
    if str(trip.itinerary_status or "").upper() not in ("READY", ""):
        raise ValueError("Your itinerary isn't ready yet.")
    import budget_guard   # realistic for this trip (length, group, distance)? Same check as saving it.
    check = budget_guard.assess_for_trip(db, trip, budget)
    if not check["ok"]:
        raise ValueError(check["message"])
    rows_list = load_rows(db, trip, today)
    rows = {r.id: r for r in rows_list}
    from trip_purpose import is_focused
    focused = bool(is_focused(getattr(trip, "purpose_type", None)))
    # The plan's cost = activities + travel there and back (itinerary_service.plan_cost, the budget strip's Planned).
    # Travel can't be changed here; it only moves the gap.
    import itinerary_service as svc
    travel = svc.trip_transport_cost(db, trip.id)
    planned = planned_cost(rows_list) + travel
    # An upgrade keeps an estimate for stays and everyday meals (hotels have no price in the plan) out of the room.
    dining = sum(r.cost or 0 for r in rows_list if r.activity_type.upper() == "DINING")
    reserve = budget_guard.reserve_for_plan(trip, budget, dining)
    spendable = budget - reserve
    current = _num((trip.budget or {}).get("targetAmount"))
    leaning = CUT if planned > budget else UPGRADE
    changeable = [r for r in rows_list if lock_reason(r, leaning, focused) is None]
    direction = classify(planned, budget, len(changeable))
    if direction == UPGRADE and planned >= spendable:
        direction = FITS   # what's left over is for stays and meals
    locked_cost = sum((r.cost or 0) for r in rows_list
                      if lock_reason(r, leaning, focused) is not None and (r.cost or 0) > 0) + travel
    target = spendable if direction == UPGRADE else budget   # what select_changes fills up to / cuts down to
    result: Dict[str, Any] = {
        "proposalId": None, "direction": direction, "currentBudget": int(current) if current else None, "newBudget": budget,
        "plannedBefore": planned, "plannedAfter": planned, "reachesTarget": planned <= budget,
        "shortfall": max(0, planned - budget), "lockedCost": locked_cost, "transportCost": travel,
        "stayReserve": reserve, "changes": [], "notes": [],
    }
    internal: Dict[str, Any] = {"fingerprint": "", "ids": []}
    if direction == FITS:
        if planned == budget:
            result["notes"].append("Your plan already fits this budget.")
        elif planned < budget and changeable:
            result["notes"].append(f"Your plan already fits this budget. The ₹{budget - planned:,} left is kept for "
                                   "stays and meals.")
        else:
            result["notes"].append("Nothing in this plan can be changed: it is all done, booked or fixed.")
        return {**result, "_internal": internal}

    if ai is None:
        from ai_provider import ai_provider_service
        ai = ai_provider_service
    # Opening hours (PLAN.md T4): replacements come only from pool places open at that activity's date and time.
    import open_places
    pool: Optional[List[Any]] = None
    hours_down = False
    if open_places.enabled():
        try:
            pool = open_places.trip_pool(trip)
        except open_places.PlacesUnavailable:
            hours_down = True
    context = build_ai_context(trip, rows_list, direction, planned, budget, focused, today, travel=travel,
                               reserve=reserve, pool=pool)
    try:
        raw = ai.generate_budget_rebalance(context)
    except Exception as err:
        log.warning("[BUDGET REBALANCE] model call failed: %s", type(err).__name__)
        raise RebalanceUnavailable("Budget AI couldn't suggest changes right now. Please try again in a moment.") from err
    from ai_provider import ai_provider_name
    verify = search_fn is not None or ai_provider_name() != "mock"
    changes = validate_candidates((raw or {}).get("candidates"), rows, trip, direction, search_fn=search_fn,
                                  verify=verify, focused=focused, pool=pool, hours_down=hours_down)
    per_day = day_counts(rows_list)
    changes, after, reaches = select_changes(changes, planned, target, direction, per_day)
    if direction == CUT and not reaches:
        changes = add_removals_to_reach(changes, rows_list, planned, budget, focused)
        changes, after, reaches = select_changes(changes, planned, target, direction, per_day)
    unchecked = sum(1 for c in changes if c.kind == REPLACE and c.after and c.after.get("verifyStatus") is None and verify)
    result.update(plannedAfter=after, reachesTarget=reaches, shortfall=max(0, after - budget) if direction == CUT else 0,
                  changes=[c.to_dict() for c in changes])
    if direction == CUT and not reaches:
        fixed = [p for p, v in (("travel there and back", travel), ("activities that are done, booked or fixed",
                                                                    locked_cost - travel)) if v > 0]
        result["notes"].append(
            (f"₹{locked_cost:,} of this plan is {' and '.join(fixed)}, so it can't change. " if fixed else "")
            + "Every day keeps at least one activity. This is the closest the plan can get.")
    if not changes or (direction == UPGRADE and not any(c.recommended for c in changes)):
        result["notes"].append(f"No upgrade fits in the extra ₹{target - planned:,}." if direction == UPGRADE
                               else "No good swaps found.")
    if hours_down:
        result["notes"].append("Can't check opening hours right now, so only removals are suggested.")
    if unchecked:
        result["notes"].append(f"{unchecked} suggestion{'s' if unchecked != 1 else ''} couldn't be checked on Google right now.")
    internal.update(fingerprint=fingerprint(rows, [c.activity_id for c in changes]), ids=[c.activity_id for c in changes])
    log.info("[BUDGET REBALANCE] trip=%s direction=%s planned=%s budget=%s candidates=%s recommended=%s",
             trip.id, direction, planned, budget, len(changes), sum(1 for c in changes if c.recommended))
    return {**result, "_internal": internal}


def _rget(redis, key: str) -> Optional[str]:
    try:
        return redis.get(key) if redis is not None else None
    except Exception:
        return None


def _rset(redis, key: str, value: str, ttl: int) -> bool:
    try:
        if redis is None:
            return False
        redis.setex(key, ttl, value)
        return True
    except Exception:
        return False


def _rtake(redis, key: str) -> Optional[str]:
    """The value, removed in the same step: a preview or undo is used once, even if two requests race."""
    raw = _rget(redis, key)
    if raw is None:
        return None
    try:
        return raw if redis.delete(key) else None
    except Exception:
        return None


def propose(db: Session, redis, user_id: str, trip_id: str, amount: Any, **kw) -> Dict[str, Any]:
    """propose_changes + the preview stored for apply(). Without Redis the changes are still returned (proposalId None)
    and only 'save the budget' can be applied."""
    from ownership import find_owned_trip
    trip = find_owned_trip(db, trip_id, user_id)
    if trip is None:
        raise ValueError("Trip not found")
    full = propose_changes(db, trip.id, amount, trip=trip, **kw)
    internal = full.pop("_internal")
    pid = uuid.uuid4().hex[:16]
    stored = {"userId": user_id, "tripId": trip.id, "amount": full["newBudget"], "fingerprint": internal["fingerprint"],
              "ids": internal["ids"], "changes": full["changes"], "createdAt": time.time()}
    if _rset(redis, _PROPOSAL_KEY.format(user=user_id, trip=trip.id, pid=pid), json.dumps(stored), PROPOSAL_TTL_S):
        full["proposalId"] = pid
    return full


def recommended_ids(proposal: Dict[str, Any]) -> List[str]:
    return [c["id"] for c in proposal.get("changes") or [] if c.get("recommended")]


# ---------------------------------------------------------------- apply / undo

def _row_dict(act: ItineraryActivityModel) -> Dict[str, Any]:
    return {c.name: getattr(act, c.name) for c in ItineraryActivityModel.__table__.columns}


def apply(db: Session, redis, user_id: str, trip_id: str, proposal_id: Optional[str], change_ids: List[str],
          amount: Any = None, *, today: Optional[date] = None) -> Dict[str, Any]:
    """Saves the proposal's budget and the chosen changes in one transaction. proposal_id None = 'save the budget only'
    (needs `amount`). Nothing is written if the plan changed since the preview (StaleProposal)."""
    import itinerary_service as svc
    from ownership import find_owned_trip
    trip = find_owned_trip(db, trip_id, user_id)
    if trip is None:
        raise ValueError("Trip not found")
    change_ids = [str(i) for i in (change_ids or [])]

    stored: Optional[Dict[str, Any]] = None
    key = None
    if proposal_id:
        key = _PROPOSAL_KEY.format(user=user_id, trip=trip.id, pid=proposal_id)
        raw = _rtake(redis, key)
        if raw is None:
            raise ProposalExpired("These suggestions have expired. Please run Budget AI again.")
        stored = json.loads(raw)
        amount = stored["amount"]
    elif change_ids:
        raise ProposalExpired("These suggestions have expired. Please run Budget AI again.")
    if amount is None:
        raise ValueError("Enter the budget in rupees.")

    try:
        changes = [Change.from_dict(d) for d in (stored or {}).get("changes", [])]
        by_id = {c.id: c for c in changes}
        unknown = [i for i in change_ids if i not in by_id]
        if unknown:
            raise ValueError("Some of the selected changes are not part of these suggestions.")
        chosen = [by_id[i] for i in dict.fromkeys(change_ids)]

        rows = {r.id: r for r in load_rows(db, trip, today)}
        if stored and fingerprint(rows, stored.get("ids") or []) != stored.get("fingerprint"):
            raise StaleProposal("Your plan changed since these suggestions were made. Please run Budget AI again.")
        for c in chosen:
            r = rows.get(c.activity_id)
            if r is None or r.base_lock:
                raise StaleProposal("Your plan changed since these suggestions were made. Please run Budget AI again.")

        previous_budget = dict(trip.budget or {})
        snapshot_rows = []
        for c in chosen:
            act = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == c.activity_id).first()
            if act is None:
                raise StaleProposal("Your plan changed since these suggestions were made. Please run Budget AI again.")
            snapshot_rows.append(_row_dict(act))

        new_budget = svc.set_trip_budget_amount(db, trip.id, amount, commit=False)
        for c in chosen:
            act = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == c.activity_id).first()
            if c.kind == REMOVE:
                db.delete(act)
                continue
            a = c.after or {}
            act.title = a["title"]
            act.description = a.get("description")
            act.location_name = a.get("locationName") or a["title"]
            act.latitude, act.longitude = a.get("latitude"), a.get("longitude")
            act.estimated_cost_inr = int(a["cost"])
            act.place_id, act.verify_status = a.get("placeId"), a.get("verifyStatus")
            act.hours_status = a.get("hoursStatus")
        db.commit()
    except Exception:
        db.rollback()
        if key and stored:                  # a failed apply keeps the preview, so the user can try again
            _rset(redis, key, json.dumps(stored), PROPOSAL_TTL_S)
        raise

    ids = [c.activity_id for c in chosen]
    after_rows = {r.id: r for r in load_rows(db, trip, today)}
    undo_id = None
    snapshot = {"userId": user_id, "tripId": trip.id, "previousBudget": previous_budget, "budgetAfter": new_budget,
                "rows": snapshot_rows, "afterFingerprint": fingerprint(after_rows, ids), "ids": ids, "appliedAt": time.time()}
    uid = uuid.uuid4().hex[:16]
    if _rset(redis, _UNDO_KEY.format(user=user_id, trip=trip.id, uid=uid), json.dumps(snapshot, default=str), UNDO_TTL_S):
        undo_id = uid
        _rset(redis, _LAST_UNDO_KEY.format(user=user_id, trip=trip.id), uid, UNDO_TTL_S)
    log.info("[BUDGET REBALANCE] applied trip=%s changes=%s undo=%s", trip.id, len(chosen), bool(undo_id))
    return {"budget": new_budget, "applied": len(chosen), "undoId": undo_id,
            "plannedAfter": planned_cost(after_rows.values()) + svc.trip_transport_cost(db, trip.id)}


def undo(db: Session, redis, user_id: str, trip_id: str, undo_id: Optional[str] = None, *, today: Optional[date] = None) -> Dict[str, Any]:
    """Puts back what the last apply changed: the old rows (same ids, removed ones re-inserted) and the old budget.
    Refused if those rows, or the budget, were edited since."""
    from ownership import find_owned_trip
    trip = find_owned_trip(db, trip_id, user_id)
    if trip is None:
        raise ValueError("Trip not found")
    last_key = _LAST_UNDO_KEY.format(user=user_id, trip=trip.id)
    uid = undo_id or _rget(redis, last_key)
    if not uid:
        raise ProposalExpired("There is nothing to undo.")
    key = _UNDO_KEY.format(user=user_id, trip=trip.id, uid=uid)
    raw = _rget(redis, key)
    if raw is None:
        raise ProposalExpired("This can no longer be undone.")
    snap = json.loads(raw)
    rows = {r.id: r for r in load_rows(db, trip, today)}
    if fingerprint(rows, snap["ids"]) != snap["afterFingerprint"] or (trip.budget or {}) != snap["budgetAfter"]:
        raise StaleProposal("The plan or its budget was edited after this change, so it can't be undone safely.")
    day_ids = {d[0] for d in db.query(ItineraryDayModel.id).filter(ItineraryDayModel.id.in_({r["day_id"] for r in snap["rows"]})).all()} \
        if snap["rows"] else set()
    if any(r["day_id"] not in day_ids for r in snap["rows"]):
        raise StaleProposal("The itinerary was rebuilt after this change, so it can't be undone.")
    if not _rtake(redis, key):
        raise ProposalExpired("This can no longer be undone.")
    try:
        for saved in snap["rows"]:
            act = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == saved["id"]).first()
            if act is None:
                db.add(ItineraryActivityModel(**saved))
            else:
                for col, val in saved.items():
                    setattr(act, col, val)
        trip.budget = snap["previousBudget"]
        db.commit()
    except Exception:
        db.rollback()
        _rset(redis, key, raw, UNDO_TTL_S)
        raise
    try:
        if _rget(redis, last_key) == uid:
            redis.delete(last_key)
    except Exception:
        pass
    log.info("[BUDGET REBALANCE] undone trip=%s rows=%s", trip.id, len(snap["rows"]))
    return {"budget": snap["previousBudget"], "restored": len(snap["rows"])}


def status(db: Session, redis, user_id: str, trip_id: str) -> Dict[str, Any]:
    """{lastUndo: {undoId, changes, previousAmount, appliedAt} | None}: lets the dialog offer Undo for an apply made
    earlier (including one made by voice)."""
    from ownership import find_owned_trip
    trip = find_owned_trip(db, trip_id, user_id)
    if trip is None:
        raise ValueError("Trip not found")
    uid = _rget(redis, _LAST_UNDO_KEY.format(user=user_id, trip=trip.id))
    raw = _rget(redis, _UNDO_KEY.format(user=user_id, trip=trip.id, uid=uid)) if uid else None
    if not raw:
        return {"lastUndo": None}
    snap = json.loads(raw)
    return {"lastUndo": {"undoId": uid, "changes": len(snap.get("rows") or []),
                         "previousAmount": (snap.get("previousBudget") or {}).get("targetAmount"),
                         "appliedAt": snap.get("appliedAt")}}
