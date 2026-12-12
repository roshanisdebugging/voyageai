"""
Alternatives + swap + undo for one itinerary slot (database side of swap_engine.py).

  alternatives()  GET  /api/itinerary/{id}/slots/{slot_id}/alternatives
  swap()          POST /api/itinerary/{id}/slots/{slot_id}/swap       {activity_id: <option id>}
  remove()        DELETE /api/itinerary/{id}/slots/{slot_id}
  undo()          POST /api/itinerary/{id}/undo      (undoes a swap AND a removal: one snapshot stack)

{id} is the itinerary id or the trip id. {slot_id} is the itinerary_activities row id.

Where the numbers come from:
  - candidates: the trip's opening-hours pool (open_places.trip_pool, Google only). Nothing else is ever offered.
  - budget B: trips.budget.targetAmount. Fixed = the stay estimate (budget_guard) + intercity travel
    (itinerary_service.trip_transport_cost). C = fixed + the known activity costs, the same costs the budget strip sums.
  - a candidate's COST is an ESTIMATE (Google gives no ticket / menu price here): per person by place type and the trip's
    budget tier, children counting half. Every option says costEstimated:true. The current item keeps its real cost.
  - pinned (never moved, removed or swapped): done, confirmed / booked, transit, stay, past days, a checked plan.
Undo: the day's rows are snapshotted in Redis (24 h) before the swap; undo restores them column by column, refused if the
day was edited since.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import date as _date
from typing import Any, Callable, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

import open_places
import swap_engine as E
from models_itinerary import ItineraryActivityModel, ItineraryDayModel, ItineraryModel
from models_package import TripExpenseModel, TripStayModel, TripTransportModel

UNDO_TTL_S = 86_400
UNDO_KEY = "swap:undo:{user}:{trip}"
UNDO_DEPTH = 10
_PIN_LOCKS = {"checked_plan", "done", "booked", "transit", "past_day"}   # budget_rebalance.load_rows' reasons

# Rupees per person (children half), by budget tier. An estimate, labelled as one in every option.
_MEAL_PP = {"BUDGET": 220, "MODERATE": 420, "PREMIUM": 800, "LUXURY": 1600}
_ENTRY_PP = {"BUDGET": 40, "MODERATE": 80, "PREMIUM": 150, "LUXURY": 250}
_FREE_TYPES = {"park", "beach", "hindu_temple", "place_of_worship", "church", "mosque", "natural_feature", "garden",
               "hiking_area", "national_park", "market", "street_market", "city_hall", "plaza"}
_FOOD_CHEAP = {"cafe", "bakery", "coffee_shop", "tea_house", "meal_takeaway", "fast_food_restaurant", "ice_cream_shop",
               "dessert_shop", "sweets_shop", "food_court"}
_FOOD_RICH = {"fine_dining_restaurant", "steak_house", "seafood_restaurant", "wine_bar", "resort_hotel"}
_SIGHT_RICH = {"amusement_park", "water_park", "zoo", "aquarium", "adventure_sports_center", "spa"}


class SwapError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message

    def as_detail(self) -> Dict[str, Any]:
        return {"error_code": self.code, "message": self.message}


# ---------------------------------------------------------------- cost estimate for a candidate

def tier_multiplier(types: List[str], kind: str, price_level: Optional[int] = None) -> float:
    """How a place's type compares with a typical one of its kind: free parks / temples 0, cheap cafes 0.55, a typical
    restaurant or sight 1, fine dining 1.8, theme parks 2.5, spas 3. Google's price level overrides it when known."""
    t = set(types or [])
    if kind == "food":
        mult = 0.55 if t & _FOOD_CHEAP else 1.8 if t & _FOOD_RICH else 1.0
        if price_level is not None:
            mult = {0: 0.0, 1: 0.55, 2: 1.0, 3: 1.8, 4: 3.0}.get(int(price_level), mult)
        return mult
    if t & _SIGHT_RICH:
        return 3.0 if "spa" in t else 2.5
    if t & _FREE_TYPES and not t & {"museum", "tourist_attraction", "historical_landmark"}:
        return 0.0
    return 1.0


def estimate_cost(types: List[str], kind: str, level: str, adults: int, children: int,
                  price_level: Optional[int] = None, reference: Optional[int] = None) -> int:
    """Whole-group rupees for one visit / meal. Deterministic, never random, never from a model.
    reference = the typical cost of this kind in THIS plan (median of its known costs): the plan's own costs come from
    the planner, so candidates are priced on the same scale. Without one, a per-person table by budget tier."""
    heads = max(1, adults) + 0.5 * max(0, children)
    mult = tier_multiplier(types, kind, price_level)
    if reference is not None and reference > 0:
        base_group = float(reference)
    else:
        per_person = (_MEAL_PP if kind == "food" else _ENTRY_PP).get(level, (_MEAL_PP if kind == "food" else _ENTRY_PP)["MODERATE"])
        base_group = per_person * heads
    return int(round(base_group * mult / 10.0) * 10)


# ---------------------------------------------------------------- loading

def _minutes(time_slot: Optional[str], activity_type: Optional[str]) -> Tuple[int, int, Optional[int]]:
    """(start, visit, latest_start). A word slot ("Afternoon") is flexible: start = its window start."""
    lo, hi, visit = open_places.slot_window(time_slot, activity_type)
    exact = hi - lo == visit
    return lo, visit, (None if exact else max(lo, hi - visit))


def fmt_slot(m: int) -> str:
    m = int(m) % 1440
    h12 = (m // 60) % 12 or 12
    return f"{h12:02d}:{m % 60:02d} {'AM' if m < 720 else 'PM'}"


def resolve_trip(db: Session, user_id: str, ref: str):
    """{id} is an itinerary id or a trip id; the trip must be the caller's."""
    from ownership import find_owned_trip
    itin = db.query(ItineraryModel).filter(ItineraryModel.id == ref).first()
    trip_id = itin.trip_id if itin else ref
    trip = find_owned_trip(db, trip_id, user_id)
    if trip is None:
        raise SwapError(404, "trip_not_found", "Trip not found")
    return trip


def _level(trip, budget: Optional[int], adults: int, children: int) -> str:
    stored = str((trip.budget or {}).get("level") or "").upper()
    if stored in _MEAL_PP:
        return stored
    if budget:
        from trip_lifecycle import budget_level_for
        return budget_level_for(float(budget), int(trip.total_days or 1), adults, children)
    return "MODERATE"


def plan_totals(db: Session, trip, rows) -> Dict[str, Any]:
    import budget_guard
    import itinerary_service as svc
    raw = (trip.budget or {}).get("targetAmount")
    budget = int(round(float(raw))) if isinstance(raw, (int, float)) and raw > 0 else None
    transport = int(svc.trip_transport_cost(db, trip.id))
    stored = ((trip.budget or {}).get("reserve") or {}).get("stays")
    if isinstance(stored, (int, float)):
        stay = int(stored)
    else:
        stay = int(budget_guard.reserve_parts_for_trip(trip, budget)["stays"]) if budget else 0
    activities = sum(r.cost for r in rows if r.cost is not None and r.cost > 0)
    committed = stay + transport + activities
    return {"budget": budget, "committed": committed, "left": None if budget is None else budget - committed,
            "activities": activities, "fixed": {"stay": stay, "transport": transport}}


class _Loaded:
    """Everything one request needs, read once."""

    def __init__(self, db: Session, user_id: str, ref: str, slot_id: str):
        import budget_rebalance as BR
        from ownership import find_owned_activity
        from budget_guard import trip_heads
        self.db = db
        self.trip = resolve_trip(db, user_id, ref)
        owned = find_owned_activity(db, slot_id, user_id)
        if not owned or owned[1].id != self.trip.id:
            raise SwapError(404, "slot_not_found", "Activity not found")
        self.act: ItineraryActivityModel = owned[0]
        try:
            self.rows = BR.load_rows(db, self.trip)
        except ValueError:
            raise SwapError(404, "itinerary_not_found", "Itinerary not found")
        self.row = next(r for r in self.rows if r.id == self.act.id)
        self.adults, self.children = trip_heads(self.trip)
        self.totals = plan_totals(db, self.trip, self.rows)
        self.level = _level(self.trip, self.totals["budget"], self.adults, self.children)
        self.day_rows = sorted((r for r in self.rows if r.day_id == self.row.day_id),
                               key=lambda r: (_minutes(r.time_slot, r.activity_type)[0], r.id))
        self.slots: List[E.Slot] = [self._slot(r) for r in self.day_rows]
        self.index = next(i for i, r in enumerate(self.day_rows) if r.id == self.row.id)
        self.slot = self.slots[self.index]
        self.prev = next((s for s in reversed(self.slots[:self.index]) if s.lat is not None), None)
        self.nxt = next((s for s in self.slots[self.index + 1:] if s.lat is not None), None)

    @staticmethod
    def _slot(r) -> E.Slot:
        start, visit, latest = _minutes(r.time_slot, r.activity_type)
        kind = open_places.kind_for(r.activity_type)
        pinned = r.base_lock in _PIN_LOCKS or kind is None
        return E.Slot(id=r.id, title=r.title, kind=kind, start=start, visit=visit, lat=r.lat, lng=r.lng, cost=r.cost,
                      place_id=r.place_id, pinned=pinned, activity_type=r.activity_type, latest_start=latest)

    def context(self, pool: List[open_places.OpenPlace]) -> E.Context:
        import restaurant_ranking as RR
        diet = RR.resolve_diet(self.trip.user_id, self.trip.id, db=self.db)
        return E.Context(
            budget=self.totals["budget"], fixed_cost=self.totals["fixed"]["stay"] + self.totals["fixed"]["transport"],
            plan_costs={r.id: r.cost for r in self.rows}, adults=self.adults, children=self.children, diet=diet,
            styles=tuple(open_places.trip_styles(self.trip)),
            taken_place_ids=tuple(r.place_id for r in self.rows if r.place_id),
            taken_names=tuple(E.norm_name(r.title) for r in self.rows))

    def candidates(self, pool: List[open_places.OpenPlace]) -> List[E.Candidate]:
        kind = self.slot.kind
        known = sorted(r.cost for r in self.rows if r.cost and r.cost > 0 and open_places.kind_for(r.activity_type) == kind)
        reference = known[len(known) // 2] if known else None
        out: List[E.Candidate] = []
        for p in pool:
            if p.kind != kind:
                continue
            ok = open_places.is_open(p, self.row.date, self.row.time_slot, self.row.activity_type)
            until = None
            if ok:
                start = max(self.slot.start, 0)
                ends = [b for a, b in open_places.pairs_on(p, self.row.date) if a <= start + 1 < b or a >= start]
                until = min(ends) if ends else None
            out.append(E.Candidate(
                id=p.ref, place_id=p.place_id, name=p.name, kind=p.kind, lat=p.lat, lng=p.lng, types=list(p.types),
                rating=p.rating, cost=estimate_cost(p.types, p.kind, self.level, self.adults, self.children, reference=reference),
                cost_estimated=True, open_ok=bool(ok), open_until=until,
                duration=open_places.visit_minutes(self.row.activity_type)))
        return out


def _pool_for(trip, pool: Optional[List[open_places.OpenPlace]]) -> List[open_places.OpenPlace]:
    if pool is not None:
        return pool
    try:
        return open_places.trip_pool(trip)
    except open_places.PlacesUnavailable:
        raise SwapError(503, "places_unavailable", "Alternatives aren't available right now. Please try again shortly.")


def _current_card(L: _Loaded, pool: List[open_places.OpenPlace]) -> Tuple[Dict[str, Any], Optional[E.Candidate]]:
    p = next((x for x in pool if x.place_id and x.place_id == L.row.place_id), None)
    card = {"id": L.row.id, "name": L.row.title, "timeSlot": L.row.time_slot, "cost": L.row.cost, "costEstimated": False,
            "placeId": L.row.place_id, "kind": L.slot.kind, "rating": p.rating if p else None, "image": None,
            "latitude": L.row.lat, "longitude": L.row.lng, "pinned": L.slot.pinned}
    cand = (E.Candidate(id=p.ref, place_id=p.place_id, name=p.name, kind=p.kind, lat=p.lat, lng=p.lng,
                        types=list(p.types), rating=p.rating, cost=L.row.cost) if p else None)
    return card, cand


# ---------------------------------------------------------------- GET alternatives

def alternatives(db: Session, user_id: str, ref: str, slot_id: str, *, pool=None,
                 phrase_fn: Optional[Callable[[Dict[str, Any]], Optional[str]]] = None) -> Dict[str, Any]:
    L = _Loaded(db, user_id, ref, slot_id)
    if L.slot.pinned:
        raise SwapError(409, "slot_pinned", "This stop is fixed (done, booked or travel) and can't be swapped.")
    pool = _pool_for(L.trip, pool)
    ctx = L.context(pool)
    result = E.build_alternatives(L.slot, L.candidates(pool), ctx, L.prev, L.nxt, current=_current_card(L, pool)[1],
                                  phrase_fn=phrase_fn)
    current, _ = _current_card(L, pool)
    return {"current": current, "options": result["options"], "headroom_inr": result["headroom_inr"],
            "headroom_limited": result["headroom_limited"], "upgrade_gap_inr": result["upgrade_gap_inr"],
            "totals": L.totals, "weights": result["weights"]}


# ---------------------------------------------------------------- undo store

def _undo_load(redis, user_id: str, trip_id: str) -> List[Dict[str, Any]]:
    try:
        raw = redis.get(UNDO_KEY.format(user=user_id, trip=trip_id))
        return json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw) if raw else []
    except Exception:
        return []


def _undo_save(redis, user_id: str, trip_id: str, stack: List[Dict[str, Any]]) -> None:
    redis.setex(UNDO_KEY.format(user=user_id, trip=trip_id), UNDO_TTL_S, json.dumps(stack[-UNDO_DEPTH:]))


def _row_values(a: ItineraryActivityModel) -> Dict[str, Any]:
    return {c.name: getattr(a, c.name) for c in ItineraryActivityModel.__table__.columns}


def day_fingerprint(db: Session, day_id: str) -> str:
    rows = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == day_id).all()
    data = sorted(json.dumps(_row_values(a), sort_keys=True, default=str) for a in rows)
    return hashlib.sha256("|".join(data).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- POST swap

def swap(db: Session, redis, user_id: str, ref: str, slot_id: str, option_id: str, *, pool=None) -> Dict[str, Any]:
    L = _Loaded(db, user_id, ref, slot_id)
    if L.slot.pinned:
        raise SwapError(409, "slot_pinned", "This stop is fixed (done, booked or travel) and can't be swapped.")
    pool = _pool_for(L.trip, pool)
    ctx = L.context(pool)
    cands = L.candidates(pool)
    chosen = next((c for c in cands if c.id == option_id), None)
    place = next((p for p in pool if p.ref == option_id), None)
    if chosen is None or place is None:
        raise SwapError(404, "option_not_found", "That option isn't available any more.")
    why = E.reject_reason(L.slot, chosen, ctx, L.prev, L.nxt)
    if why:      # the same rules as the list: a stale or forged option id never goes through
        raise SwapError(409, f"option_{why}", "That option no longer fits this slot.")

    before = [(r.id, r.title, r.time_slot, r.cost) for r in L.day_rows]
    snapshot = {"day_id": L.row.day_id, "slot_id": L.row.id,
                "rows": [_row_values(a) for a in db.query(ItineraryActivityModel)
                         .filter(ItineraryActivityModel.day_id == L.row.day_id).all()]}

    def open_fn(slot: E.Slot, start: int) -> Optional[bool]:
        if not slot.place_id:
            return None
        pl = open_places.cached_place(slot.place_id)
        return None if pl is None else open_places.is_open(pl, L.row.date, fmt_slot(start), slot.activity_type)

    moved, warnings = E.retime_day(L.slots, L.index, chosen.duration, E._pt(chosen.lat, chosen.lng), open_fn=open_fn)

    act = L.act
    act.title = chosen.name
    act.description = f"Swapped in. Open {open_places.hours_text(place, L.row.date)}."
    act.location_name = chosen.name
    act.estimated_cost_inr = int(chosen.cost or 0)
    open_places.apply_place(act, place, True)
    by_id = {a.id: a for a in db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == L.row.day_id).all()}
    for sid, start in moved.items():
        by_id[sid].time_slot = fmt_slot(start)
    db.commit()

    snapshot["after_fp"] = day_fingerprint(db, L.row.day_id)
    snapshot["label"] = f"{L.row.title} → {chosen.name}"
    stack = _undo_load(redis, user_id, L.trip.id)
    stack.append(snapshot)
    _undo_save(redis, user_id, L.trip.id, stack)

    import budget_rebalance as BR
    rows_after = BR.load_rows(db, L.trip)
    totals = plan_totals(db, L.trip, rows_after)
    diff = {"changed": [{"slotId": L.row.id, "before": {"name": L.row.title, "cost": L.row.cost},
                         "after": {"name": chosen.name, "cost": int(chosen.cost or 0), "costEstimated": True}}],
            "moved": [{"slotId": sid, "title": by_id[sid].title, "from": next(b[2] for b in before if b[0] == sid),
                       "to": fmt_slot(start)} for sid, start in moved.items()]}
    return {"plan_diff": diff, "totals": totals, "warnings": warnings, "can_undo": True,
            "label": snapshot["label"]}


# ---------------------------------------------------------------- DELETE remove

_LINKED = (("stay", TripStayModel), ("transport", TripTransportModel), ("expense", TripExpenseModel))


def _linked_ids(db: Session, activity_id: str) -> Dict[str, List[str]]:
    """Rows that point at an activity (deleting it sets their activity_id to NULL): remembered so Undo can re-link."""
    return {key: [r.id for r in db.query(model).filter(model.activity_id == activity_id).all()] for key, model in _LINKED}


def remove(db: Session, redis, user_id: str, ref: str, slot_id: str) -> Dict[str, Any]:
    """Delete one stop. The same pin rule as swap (409 slot_pinned); the later stops are re-timed the way a swap
    re-times them (from the stop before it); a day left with no stops stays, empty. Undo is the swap snapshot stack."""
    L = _Loaded(db, user_id, ref, slot_id)
    if L.slot.pinned:
        raise SwapError(409, "slot_pinned", "This stop is fixed (done, booked or travel) and can't be removed.")

    before = [(r.id, r.title, r.time_slot, r.cost) for r in L.day_rows]
    snapshot = {"day_id": L.row.day_id, "slot_id": L.row.id, "removed": True,
                "rows": [_row_values(a) for a in db.query(ItineraryActivityModel)
                         .filter(ItineraryActivityModel.day_id == L.row.day_id).all()],
                "links": _linked_ids(db, L.row.id)}

    def open_fn(slot: E.Slot, start: int) -> Optional[bool]:
        if not slot.place_id:
            return None
        pl = open_places.cached_place(slot.place_id)
        return None if pl is None else open_places.is_open(pl, L.row.date, fmt_slot(start), slot.activity_type)

    rest = [s for s in L.slots if s.id != L.row.id]
    moved: Dict[str, int] = {}
    warnings: List[Dict[str, Any]] = []
    if L.index > 0:
        # The stop before it is the new "previous": the later stops are re-checked from there with the same re-timer a
        # swap uses (never earlier, pinned never moved, nothing dropped). The plan as it was is run through it first, so
        # an overlap that was already in the plan isn't "fixed" by a removal: only what the removal itself causes counts.
        anchor = rest[L.index - 1]
        pt = E._pt(anchor.lat, anchor.lng)
        start_of = {s.id: s.start for s in L.slots}
        base_moved, base_warn = E.retime_day(L.slots, L.index - 1, anchor.visit, pt, open_fn=open_fn)
        new_moved, new_warn = E.retime_day(rest, L.index - 1, anchor.visit, pt, open_fn=open_fn)
        moved = {sid: st for sid, st in new_moved.items() if st > base_moved.get(sid, start_of[sid])}
        seen = {(w["slot_id"], w["code"]) for w in base_warn}
        warnings = [w for w in new_warn if (w["slot_id"], w["code"]) not in seen]

    by_id = {a.id: a for a in db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == L.row.day_id).all()}
    for sid, start in moved.items():
        by_id[sid].time_slot = fmt_slot(start)
    db.delete(L.act)
    db.commit()

    snapshot["after_fp"] = day_fingerprint(db, L.row.day_id)
    snapshot["label"] = f"Removed {L.row.title}"
    stack = _undo_load(redis, user_id, L.trip.id)
    stack.append(snapshot)
    _undo_save(redis, user_id, L.trip.id, stack)

    import budget_rebalance as BR
    totals = plan_totals(db, L.trip, BR.load_rows(db, L.trip))
    diff = {"changed": [], "removed": [{"slotId": L.row.id, "name": L.row.title, "cost": L.row.cost}],
            "moved": [{"slotId": sid, "title": by_id[sid].title, "from": next(b[2] for b in before if b[0] == sid),
                       "to": fmt_slot(start)} for sid, start in moved.items()],
            "dayId": L.row.day_id, "dayEmpty": len(rest) == 0}
    return {"plan_diff": diff, "totals": totals, "warnings": warnings, "can_undo": True, "label": snapshot["label"]}


# ---------------------------------------------------------------- POST undo

def undo(db: Session, redis, user_id: str, ref: str) -> Dict[str, Any]:
    trip = resolve_trip(db, user_id, ref)
    stack = _undo_load(redis, user_id, trip.id)
    if not stack:
        raise SwapError(404, "nothing_to_undo", "Nothing to undo.")
    snap = stack[-1]
    if day_fingerprint(db, snap["day_id"]) != snap["after_fp"]:
        raise SwapError(409, "day_changed", "This day was changed since, so the swap can't be undone safely.")
    cols = {c.name for c in ItineraryActivityModel.__table__.columns}
    for values in snap["rows"]:
        a = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.id == values["id"]).first()
        if a is None:
            if not snap.get("removed"):      # a swap never deletes a row: this day was changed behind our back
                raise SwapError(409, "day_changed", "This day was changed since, so the swap can't be undone safely.")
            a = ItineraryActivityModel(**{k: v for k, v in values.items() if k in cols})   # a removed stop comes back whole
            db.add(a)
            db.flush()
            for key, model in _LINKED:      # what pointed at it (an expense, a stay, a transport) points at it again
                for rid in (snap.get("links") or {}).get(key, []):
                    row = db.query(model).filter(model.id == rid).first()
                    if row is not None and row.activity_id is None:
                        row.activity_id = a.id
            continue
        for k, v in values.items():
            if k in cols:
                setattr(a, k, v)
    db.commit()
    stack.pop()
    _undo_save(redis, user_id, trip.id, stack)
    import budget_rebalance as BR
    totals = plan_totals(db, trip, BR.load_rows(db, trip))
    return {"plan_diff": {"changed": [], "moved": [], "restored": snap.get("label")}, "totals": totals,
            "warnings": [], "can_undo": bool(stack)}
