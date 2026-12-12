"""
Alternatives for one itinerary slot: the pure rules (no database, no Google, no model call).

CODE chooses, filters and orders every option. A model may only phrase the one-line `why` (see `phrase_fn`), from the
numbers built here, and never sees a candidate it could add, drop or reorder.

Pipeline for slot i holding activity x (swap_service.py feeds it real rows, the tests feed it random plans):

  budget   C = fixed (stay + intercity travel) + sum(activity costs)      H = B - C        (rule B)
           candidate y is affordable  <=>  cost(y) <= cost(x) + H         (rejected, never greyed out)
  filters  hard, in this order, a failing candidate is REJECTED, never just penalised     (rule C)
             1 child-unsafe (bar / night club / 18+) when the party has a child
             2 diet, food slots only: restaurant_ranking.match_level(place, diet) == -1
             3 closed in the slot window or that weekday
             4 route-infeasible: travel(prev->y) + duration(y) + travel(y->next) > the window
             5 already in the trip
             6 unaffordable (rule B)
  score    0..100, ONE vocabulary for food and sights (rule D):
             quality     restaurant_ranking.quality() (rating, proximity, review count, open_now), 0..100
             preference  trip styles / diet match, 0..1
             detour      extra driving minutes against the current stop, 0..1 (0.5 = same as now)
             cost        0 while the plan is inside its budget; only when C > B it rewards the rupees saved
  shown    4 per slot, by cost delta vs the current item (rule E): > +10% UPGRADE, within +/-10% SIMILAR,
           < -10% SAVER. Top 1 SIMILAR, up to 2 UPGRADE, 1 SAVER, then ordered BY SCORE.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

import restaurant_ranking as RR

# ---------------------------------------------------------------- the weights (score = 100 * sum(w * term))
W_QUALITY = 0.45        # restaurant_ranking.quality() / 100
W_PREFERENCE = 0.25     # style / diet match
W_DETOUR = 0.15         # less driving than the current stop
W_COST = 0.15           # ZERO unless the plan is over budget (cost_term below)
WEIGHTS = {"quality": W_QUALITY, "preference": W_PREFERENCE, "detour": W_DETOUR, "cost": W_COST}

SIMILAR_BAND = 0.10     # within +/-10% of the current cost
SHOWN = 4
MAX_UPGRADES = 2
DAY_END_MIN = 22 * 60
CITY_KMH = 22.0         # straight-line distance -> driving minutes (an estimate, never a Google call)
CITY_BASE_MIN = 4
DETOUR_SPAN_MIN = 60.0  # +30 min extra driving -> detour term 0, -30 min -> 1

UPGRADE, SIMILAR, SAVER = "UPGRADE", "SIMILAR", "SAVER"

_CHILD_UNSAFE_TYPES = {"bar", "night_club", "casino", "pub", "liquor_store", "wine_bar", "cocktail_bar", "hookah_bar",
                       "adult_entertainment"}
_CHILD_UNSAFE_NAME = re.compile(r"\b(?:bar|pub|night ?club|nightclub|lounge|brewery|brewpub|casino|hookah|18\+|adults? only)\b",
                                re.IGNORECASE)
# Meat evidence for a VEG party, from data the pool already has (name, place types). A swap is a hard filter, so unlike
# the nearby search (which only warns) a meat-led place is rejected. Pure-veg evidence (a vegetarian_restaurant type,
# "pure veg" in the name) wins over a meat word: "Veg Chicken Corner" serves mock meat.
_MEAT_TYPES = {"steak_house", "seafood_restaurant", "chicken_restaurant", "barbecue_restaurant",
               "korean_barbecue_restaurant", "kebab_shop"}


def has_meat_evidence(c: "Candidate") -> bool:
    types = set(c.types)
    pure = bool(RR._PURE.search(c.name or "") or types & {"vegetarian_restaurant", "vegan_restaurant"})
    meat = bool(RR._MEAT.search((c.name or "").lower()) or types & _MEAT_TYPES)
    return meat and not pure


_INDOOR_TYPES = {"museum", "art_gallery", "shopping_mall", "movie_theater", "aquarium", "restaurant", "cafe", "bakery",
                 "library", "spa", "performing_arts_theater", "cultural_center", "food_court"}
_STYLE_TYPES = {
    "FOODIE": {"restaurant", "cafe", "bakery", "food", "meal_takeaway", "sweets_shop", "food_court"},
    "CULTURE": {"museum", "art_gallery", "hindu_temple", "church", "mosque", "historical_landmark", "monument",
                "cultural_center", "tourist_attraction", "historical_place"},
    "CULTURAL": {"museum", "art_gallery", "hindu_temple", "church", "mosque", "historical_landmark", "monument",
                 "cultural_center", "tourist_attraction", "historical_place"},
    "NATURE": {"park", "national_park", "garden", "natural_feature", "beach", "zoo", "botanical_garden", "hiking_area"},
    "RELAXED": {"park", "garden", "spa", "beach", "cafe", "botanical_garden"},
    "RELAXATION": {"park", "garden", "spa", "beach", "botanical_garden"},
    "ADVENTURE": {"amusement_park", "water_park", "hiking_area", "adventure_sports_center", "national_park"},
    "LUXURY": {"spa", "fine_dining_restaurant", "resort_hotel"},
    "NIGHTLIFE": {"night_club", "bar", "pub"},
    "BUDGET": {"park", "hindu_temple", "market", "beach"},
}


# ---------------------------------------------------------------- data

@dataclass
class Slot:
    id: str
    title: str
    kind: Optional[str]                  # "food" | "sight" | None (transit / stay: not swappable, not movable)
    start: int                           # minutes after midnight
    visit: int                           # minutes the visit takes
    lat: Optional[float] = None
    lng: Optional[float] = None
    cost: Optional[int] = None           # None = unknown (never counted)
    place_id: Optional[str] = None
    pinned: bool = False                 # done / booked / confirmed / transit / checked plan: never moved or removed
    activity_type: str = ""
    latest_start: Optional[int] = None   # a flexible slot ("Afternoon"): it may start any time up to this

    @property
    def end(self) -> int:
        return self.start + self.visit


@dataclass
class Candidate:
    id: str                              # the place's stable ref (what POST .../swap sends back as activity_id)
    place_id: str
    name: str
    kind: str                            # "food" | "sight"
    lat: Optional[float]
    lng: Optional[float]
    types: List[str] = field(default_factory=list)
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    cost: Optional[int] = None           # for the whole group; None = unknown -> never offered (cannot prove it fits)
    cost_estimated: bool = False
    open_ok: bool = True                 # open in the slot window on that weekday (service: open_places.is_open)
    open_until: Optional[int] = None     # closing minute that day, for the badge
    duration: int = 60
    description: Optional[str] = None
    serves_vegetarian: Optional[bool] = None
    image: Optional[str] = None

    def as_place(self, distance_m: Optional[float]) -> Dict[str, Any]:
        """The dict shape restaurant_ranking reads (match_level / quality)."""
        out: Dict[str, Any] = {"name": self.name, "types": list(self.types), "rating": self.rating,
                               "userRatingCount": self.rating_count, "distance_m": distance_m, "open_now": self.open_ok,
                               "description": self.description}
        if self.serves_vegetarian is not None:
            out["servesVegetarianFood"] = self.serves_vegetarian
        return out


@dataclass
class Context:
    budget: Optional[int]                # None = no budget set: nothing is "over", rule B cannot reject
    fixed_cost: int                      # stay + intercity travel
    plan_costs: Dict[str, Optional[int]] # every activity id -> known cost (None unknown)
    adults: int = 1
    children: int = 0
    diet: str = RR.MIXED
    styles: Tuple[str, ...] = ()
    taken_place_ids: Tuple[str, ...] = ()
    taken_names: Tuple[str, ...] = ()
    day_end: int = DAY_END_MIN
    travel_fn: Optional[Callable[[Tuple[float, float], Tuple[float, float]], float]] = None


# ---------------------------------------------------------------- small helpers

def haversine_km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def travel_minutes(a: Optional[Tuple[float, float]], b: Optional[Tuple[float, float]]) -> float:
    """Driving minutes between two points (straight line at city speed). Unknown point -> 0 (no claim either way)."""
    if a is None or b is None:
        return 0.0
    return CITY_BASE_MIN + haversine_km(a, b) / CITY_KMH * 60.0


def norm_name(text: Any) -> str:
    return " ".join(str(text or "").lower().split())


def money(n: int) -> str:
    return f"₹{int(round(n)):,}"


def _pt(lat: Optional[float], lng: Optional[float]) -> Optional[Tuple[float, float]]:
    return (float(lat), float(lng)) if lat is not None and lng is not None else None


def cost_total(ctx: Context) -> int:
    return int(ctx.fixed_cost) + sum(c for c in ctx.plan_costs.values() if c is not None and c > 0)


def headroom(ctx: Context) -> Optional[int]:
    """H = B - C; None when the trip has no budget."""
    return None if ctx.budget is None else int(ctx.budget) - cost_total(ctx)


def is_child_unsafe(c: Candidate) -> bool:
    return bool(set(c.types) & _CHILD_UNSAFE_TYPES or _CHILD_UNSAFE_NAME.search(c.name or ""))


def bucket_of(cost_y: int, cost_x: int) -> str:
    if cost_x <= 0:
        return SIMILAR if cost_y <= 0 else UPGRADE
    ratio = (cost_y - cost_x) / cost_x
    return UPGRADE if ratio > SIMILAR_BAND else SAVER if ratio < -SIMILAR_BAND else SIMILAR


# ---------------------------------------------------------------- hard filters (reject, in the order of the rules)

def reject_reason(slot: Slot, y: Candidate, ctx: Context, prev: Optional[Slot], nxt: Optional[Slot]) -> Optional[str]:
    cost_x = slot.cost or 0
    if ctx.children > 0 and is_child_unsafe(y):
        return "child_unsafe"
    if slot.kind == "food" and (RR.match_level(y.as_place(None), ctx.diet) == -1
                                or (ctx.diet == RR.VEG and has_meat_evidence(y))):
        return "diet"
    if not y.open_ok:
        return "closed"
    here = _pt(y.lat, y.lng)
    t_in = travel_minutes(_pt(prev.lat, prev.lng) if prev else None, here)
    t_out = travel_minutes(here, _pt(nxt.lat, nxt.lng) if nxt else None)
    win_start = prev.end if prev is not None else slot.start
    win_end = (nxt.latest_start if nxt.latest_start is not None else nxt.start) if nxt is not None else ctx.day_end
    if t_in + y.duration + t_out > win_end - win_start:
        return "route"
    if (y.place_id and y.place_id in ctx.taken_place_ids) or norm_name(y.name) in ctx.taken_names:
        return "duplicate"
    if y.cost is None:
        return "cost_unknown"
    h = headroom(ctx)
    if h is not None and y.cost > cost_x + h:
        return "unaffordable"
    return None


# ---------------------------------------------------------------- scoring

def _style_match(y: Candidate, styles: Iterable[str]) -> Optional[float]:
    wanted = [s for s in (str(s).upper() for s in styles) if s in _STYLE_TYPES]
    if not wanted:
        return None
    return 1.0 if any(set(y.types) & _STYLE_TYPES[s] for s in wanted) else 0.0


def preference_term(y: Candidate, slot: Slot, ctx: Context) -> float:
    parts: List[float] = []
    style = _style_match(y, ctx.styles)
    if style is not None:
        parts.append(style)
    if slot.kind == "food" and ctx.diet != RR.MIXED:
        parts.append({2: 1.0, 1: 0.8, 0: 0.35}.get(RR.match_level(y.as_place(None), ctx.diet), 0.0))
    return sum(parts) / len(parts) if parts else 0.5


def detour_minutes(slot: Slot, y_lat: Optional[float], y_lng: Optional[float], prev: Optional[Slot],
                   nxt: Optional[Slot]) -> float:
    """Driving minutes with y in the slot, less the driving with the current stop (negative = y is handier)."""
    p = _pt(prev.lat, prev.lng) if prev else None
    n = _pt(nxt.lat, nxt.lng) if nxt else None
    x = _pt(slot.lat, slot.lng)
    y = _pt(y_lat, y_lng)
    if x is None or y is None:
        return 0.0
    return (travel_minutes(p, y) + travel_minutes(y, n)) - (travel_minutes(p, x) + travel_minutes(x, n))


def detour_term(extra_min: float) -> float:
    return max(0.0, min(1.0, 0.5 - extra_min / DETOUR_SPAN_MIN))


def cost_term(cost_y: int, cost_x: int, h: Optional[int]) -> float:
    """0 while the plan is inside its budget (H >= 0 or no budget): cost never breaks a tie between affordable
    options. Only a plan already over budget (H < 0) rewards the rupees a swap saves, as a share of the overshoot."""
    if h is None or h >= 0:
        return 0.0
    return max(0.0, min(1.0, (cost_x - cost_y) / float(-h)))


def anchor_distance_m(slot: Slot, lat: Optional[float], lng: Optional[float], prev: Optional[Slot]) -> Optional[float]:
    here = _pt(lat, lng)
    base = _pt(slot.lat, slot.lng) or (_pt(prev.lat, prev.lng) if prev else None)
    return None if here is None or base is None else haversine_km(base, here) * 1000.0


def score_parts(slot: Slot, y: Candidate, ctx: Context, prev: Optional[Slot], nxt: Optional[Slot]) -> Dict[str, float]:
    dist = anchor_distance_m(slot, y.lat, y.lng, prev)
    extra = detour_minutes(slot, y.lat, y.lng, prev, nxt)
    quality = RR.quality(y.as_place(dist)) / 100.0
    pref = preference_term(y, slot, ctx)
    det = detour_term(extra)
    ct = cost_term(y.cost or 0, slot.cost or 0, headroom(ctx))
    total = 100.0 * (W_QUALITY * quality + W_PREFERENCE * pref + W_DETOUR * det + W_COST * ct)
    return {"score": total, "quality": quality, "preference": pref, "detour": det, "cost": ct,
            "extra_min": extra, "distance_m": dist}


def score_current(slot: Slot, current: Optional[Candidate], ctx: Context, prev, nxt) -> Optional[float]:
    """The current item through the SAME scorer, when it is a known place with a rating; else None (no fake delta)."""
    if current is None or current.rating is None:
        return None
    cur = Candidate(**{**current.__dict__, "lat": slot.lat, "lng": slot.lng})
    return score_parts(slot, cur, ctx, prev, nxt)["score"]


# ---------------------------------------------------------------- the answer

def hhmm(m: int) -> str:
    return f"{(m // 60) % 24:02d}:{m % 60:02d}"


def badges_for(y: Candidate, slot: Slot, ctx: Context) -> List[str]:
    out: List[str] = []
    if ctx.children > 0:
        out.append("child-safe")
    if set(y.types) & _INDOOR_TYPES:
        out.append("indoor")
    if y.open_until is not None and y.open_until < 24 * 60:
        out.append(f"open till {hhmm(y.open_until)}")
    if slot.kind == "food" and ctx.diet != RR.MIXED and RR.match_level(y.as_place(None), ctx.diet) <= 0:
        out.append("checkMenu")
    return out


def why_text(parts: Dict[str, float], y: Candidate, cur_rating: Optional[float], cost_delta: int, bucket: str,
             cost_x: int) -> str:
    """One line, every clause taken from the scorer's numbers (never from a model). The option's advantages lead, the
    trade-offs follow ("13 min less driving and fits your trip style, though rated 4.3 vs 4.5"). Nothing is hidden and
    nothing is made up: a clause exists only when its number does."""
    ups: List[str] = []
    downs: List[str] = []
    neutral = ""
    extra = parts["extra_min"]
    if extra <= -3:
        ups.append(f"{int(round(-extra))} min less driving")
    elif extra >= 3:
        downs.append(f"{int(round(extra))} min more driving")
    if parts["preference"] >= 0.75:
        ups.append("fits your trip style")
    if bucket == SAVER and cost_delta < 0:
        ups.append(f"saves {money(-cost_delta)}")
    elif bucket == UPGRADE and cost_delta > 0:
        downs.append(f"{money(cost_delta)} more")
    if y.rating is not None and cur_rating is not None and abs(y.rating - cur_rating) >= 0.05:
        if y.rating > cur_rating:
            ups.append(f"rated {y.rating:.1f} vs {cur_rating:.1f}")
        else:
            downs.append(f"rated {y.rating:.1f} vs {cur_rating:.1f}")
    elif y.rating is not None:
        neutral = f"rated {y.rating:.1f}"       # a fact, not an advantage: never leads when there is a real one

    def join(items: List[str]) -> str:
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""

    if ups and downs:
        text = f"{join(ups)}, though {join(downs)}"
    elif ups:
        text = join(ups)
    elif downs:
        text = join(downs)
    else:
        text = neutral or "open at that time"
        neutral = ""
    if neutral:
        text += f" ({neutral})"
    if bucket == SIMILAR and not downs and cost_x > 0 and cost_delta == 0 and ups:
        text += ", same cost"
    return text[0].upper() + text[1:]


def build_alternatives(slot: Slot, candidates: List[Candidate], ctx: Context, prev: Optional[Slot],
                       nxt: Optional[Slot], *, current: Optional[Candidate] = None,
                       phrase_fn: Optional[Callable[[Dict[str, Any]], Optional[str]]] = None) -> Dict[str, Any]:
    """The whole answer for GET .../alternatives (minus the `current` card, which the service owns)."""
    cost_x = slot.cost or 0
    h = headroom(ctx)
    rejected: Dict[str, int] = {}
    eligible: List[Tuple[Candidate, Dict[str, float], str]] = []
    unaffordable_gaps: List[int] = []
    for y in candidates:
        if y.kind != slot.kind or (slot.place_id and y.place_id == slot.place_id):
            continue
        why = reject_reason(slot, y, ctx, prev, nxt)
        if why:
            rejected[why] = rejected.get(why, 0) + 1
            if why == "unaffordable" and y.cost is not None and h is not None:
                if bucket_of(y.cost, cost_x) == UPGRADE:
                    unaffordable_gaps.append(y.cost - (cost_x + h))
            continue
        parts = score_parts(slot, y, ctx, prev, nxt)
        eligible.append((y, parts, bucket_of(y.cost or 0, cost_x)))
    eligible.sort(key=lambda t: (-t[1]["score"], t[0].name))

    by_bucket = {UPGRADE: [], SIMILAR: [], SAVER: []}
    for item in eligible:
        by_bucket[item[2]].append(item)
    chosen: List[Tuple[Candidate, Dict[str, float], str]] = []
    chosen += by_bucket[SIMILAR][:1]
    chosen += by_bucket[UPGRADE][:MAX_UPGRADES]
    chosen += by_bucket[SAVER][:1]
    # Fill up to SHOWN with the next best by score, never a second SAVER (the old failure: an all-cheaper list).
    taken = {id(c[0]) for c in chosen}
    for item in eligible:
        if len(chosen) >= SHOWN:
            break
        if id(item[0]) in taken or item[2] == SAVER:
            continue
        chosen.append(item)
        taken.add(id(item[0]))
    # Rule A guard: an affordable option that is not cheaper than now must be in the set when one exists.
    if not any((c[0].cost or 0) >= cost_x for c in chosen):
        best = next((it for it in eligible if (it[0].cost or 0) >= cost_x and id(it[0]) not in taken), None)
        if best is not None:
            if len(chosen) >= SHOWN:
                drop = min(chosen, key=lambda t: (t[2] != SAVER, t[1]["score"]))
                chosen.remove(drop)
            chosen.append(best)
    chosen.sort(key=lambda t: (-t[1]["score"], t[0].name))
    chosen = chosen[:SHOWN]

    cur_score = score_current(slot, current, ctx, prev, nxt)
    cur_rating = current.rating if current is not None else None
    options: List[Dict[str, Any]] = []
    for y, parts, bucket in chosen:
        delta = int((y.cost or 0) - cost_x)
        facts = {"bucket": bucket, "cost_delta": delta, "score": round(parts["score"], 1),
                 "extra_min": round(parts["extra_min"], 1), "rating": y.rating, "current_rating": cur_rating}
        line = why_text(parts, y, cur_rating, delta, bucket, cost_x)
        if phrase_fn is not None:           # a model may re-word the line; it never changes which options exist
            try:
                line = phrase_fn({**facts, "why": line}) or line
            except Exception:
                pass
        options.append({
            "id": y.id, "placeId": y.place_id, "name": y.name, "image": y.image, "bucket": bucket,
            "cost": int(y.cost or 0), "costEstimated": y.cost_estimated, "cost_delta": delta,
            "score": round(parts["score"], 1),
            "score_delta": None if cur_score is None else round(parts["score"] - cur_score, 1),
            "rating": y.rating, "latitude": y.lat, "longitude": y.lng,
            "distance_m": None if parts["distance_m"] is None else int(round(parts["distance_m"])),
            "badges": badges_for(y, slot, ctx), "checkMenu": "checkMenu" in badges_for(y, slot, ctx),
            "why": line,
        })
    limited = h is not None and not any(o["bucket"] == UPGRADE for o in options) and bool(unaffordable_gaps)
    return {"options": options, "headroom_inr": h, "headroom_limited": limited,
            "upgrade_gap_inr": min(unaffordable_gaps) if limited else None,
            "rejected": rejected, "weights": WEIGHTS}


# ---------------------------------------------------------------- re-timing after a swap (rule G)

def retime_day(slots: List[Slot], index: int, new_visit: int, new_pt: Optional[Tuple[float, float]], *,
               day_end: int = DAY_END_MIN,
               open_fn: Optional[Callable[[Slot, int], Optional[bool]]] = None) -> Tuple[Dict[str, int], List[Dict[str, Any]]]:
    """Slot `index` now takes `new_visit` minutes at `new_pt`. Later slots move later only as far as needed (never
    earlier); a pinned slot never moves. Returns ({slot_id: new_start} for the ones that moved, warnings). A later
    slot that can no longer be reached in time, or that would open/close wrong, is KEPT and reported, never dropped."""
    moved: Dict[str, int] = {}
    warnings: List[Dict[str, Any]] = []
    first = slots[index]
    prev_end = first.start + new_visit
    prev_pt = new_pt
    for later in slots[index + 1:]:
        pt = _pt(later.lat, later.lng)
        arrive = prev_end + int(round(travel_minutes(prev_pt, pt)))
        start = later.start
        flexible_ok = later.latest_start is not None and arrive <= later.latest_start
        if arrive > start and not flexible_ok:
            if later.pinned:
                warnings.append({"slot_id": later.id, "title": later.title, "code": "pinned_conflict",
                                 "message": f"{later.title} is fixed at {hhmm(later.start)}, but you would arrive at "
                                            f"{hhmm(arrive)}."})
            else:
                start = arrive
                moved[later.id] = start
        if later.kind is not None and start + later.visit > day_end:
            warnings.append({"slot_id": later.id, "title": later.title, "code": "past_day_end",
                             "message": f"{later.title} would run past {hhmm(day_end)}."})
        if open_fn is not None and later.kind is not None and start != later.start:
            ok = open_fn(later, start)
            if ok is False:
                warnings.append({"slot_id": later.id, "title": later.title, "code": "closed_before_arrival",
                                 "message": f"{later.title} would close before you arrive ({hhmm(start)})."})
        prev_end = start + later.visit
        prev_pt = pt or prev_pt
    return moved, warnings
