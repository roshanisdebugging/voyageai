"""
Save My Day: the feasibility search for the rest of ONE day. Pure: no network, no database, no AI. Everything it
needs is passed in, including the travel times (route_minutes).

replan_day(stops, start_min, event, max_walk_m, route_minutes, buffer_min=15, ...) tries every subset and order of up
to MAX_STOPS stops, with the fixed event in every position, and keeps the plan with the most important stops, the hotel
before the event, and the least travel.

Hard rules: opening hours (open_places.is_open), the event's time minus the buffer, booked intervals (`blocked`), and
nothing past day_end_min. With a walking limit an OPTIONAL stop is only reachable on foot within that limit; the hotel
and the event may be reached by vehicle (the leg says "drive").

Times are minutes after midnight (India time). A point is (lat, lng).
route_minutes(a, b, "walk" | "drive") -> (minutes, metres), or None when there is no route.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import permutations
from math import asin, cos, radians, sin, sqrt
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from open_places import is_open, pairs_on, visit_minutes

MAX_STOPS = 6
BUFFER_MIN = 15
DEFAULT_MAX_WALK_M = 600          # "zyada chal nahi sakti": an assumption, and the preview says so
EASY_WALK_M = 1000                # without a limit: walk up to this far, else drive
DAY_END_MIN = 23 * 60
HOTEL_VISIT_MIN = 30
WEIGHT = {"hotel": 100, "dining": 10, "sight": 1}     # optional sightseeing is the first to go

Point = Tuple[float, float]


@dataclass
class Stop:
    key: str                              # the activity id, or "hotel" for a hotel not in the itinerary
    title: str
    point: Point
    kind: str = "sight"                   # hotel | dining | sight
    activity_type: str = "SIGHTSEEING"
    hours: Any = None                     # open_places.OpenPlace, or None = unknown

    @property
    def visit_min(self) -> int:
        return HOTEL_VISIT_MIN if self.kind == "hotel" else visit_minutes(self.activity_type)


@dataclass
class FixedEvent:
    title: str
    point: Point
    minute: int
    confirmed: bool = False               # False: the time was said by the user or read from the plan
    visit_min: int = 60
    key: str = "event"


@dataclass
class Planned:
    key: str
    title: str
    start: int
    mode: str                             # "walk" | "drive": how to get here
    travel_min: int
    depart: int                           # when to set off for it


@dataclass
class DayPlan:
    status: str                           # "ok" | "fallback" | "impossible"
    reason: Optional[str] = None          # hotel_after_event | hotel_dropped | event_tight | event_missed | no_route
    stops: List[Planned] = field(default_factory=list)       # in visiting order, the event included
    skipped: List[Stop] = field(default_factory=list)
    leave_by: Optional[int] = None        # latest time to set off for the event
    event_arrival: Optional[int] = None
    travel_min: int = 0
    uncertain: List[str] = field(default_factory=list)
    unknown_hours: List[str] = field(default_factory=list)


def metres(a: Point, b: Point) -> float:
    dlat, dlng = radians(b[0] - a[0]), radians(b[1] - a[1])
    h = sin(dlat / 2) ** 2 + cos(radians(a[0])) * cos(radians(b[0])) * sin(dlng / 2) ** 2
    return 2 * 6371000.0 * asin(sqrt(h))


def hhmm(minute: int) -> str:
    return f"{minute // 60 % 24:02d}:{minute % 60:02d}"


def _earliest(stop: Stop, arrive: int, date: str, blocked: Sequence[Tuple[int, int]], day_end: int) -> Optional[int]:
    """The first minute >= arrive at which the whole visit fits: open, clear of booked intervals, before day end."""
    visit = stop.visit_min
    candidates = [arrive] + [end for _a, end in blocked if end > arrive]
    if stop.hours is not None:
        candidates += [a for a, _b in pairs_on(stop.hours, date) if a > arrive]
    for start in sorted(set(candidates)):
        if start + visit > day_end:
            return None
        if any(start < end and a < start + visit for a, end in blocked):
            continue
        if stop.hours is not None and not is_open(stop.hours, date, hhmm(start), stop.activity_type):
            continue
        return start
    return None


def replan_day(stops: Sequence[Stop], start_min: int, event: Optional[FixedEvent], max_walk_m: Optional[int],
               route_minutes: Callable[[Point, Point, str], Optional[Tuple[int, float]]], buffer_min: int = BUFFER_MIN,
               *, start_point: Point, date: str, blocked: Sequence[Tuple[int, int]] = (),
               day_end_min: int = DAY_END_MIN) -> DayPlan:
    stops = list(stops)[:MAX_STOPS]
    seen: Dict[Tuple[Point, Point, str], Optional[Tuple[int, float]]] = {}
    walk_cap = max_walk_m if max_walk_m is not None else EASY_WALK_M

    def route(a: Point, b: Point, mode: str):
        key = (a, b, mode)
        if key not in seen:
            seen[key] = route_minutes(a, b, mode)
        return seen[key]

    def leg(a: Point, b: Point, required: bool) -> Optional[Tuple[int, str]]:
        if metres(a, b) <= walk_cap:               # a walking route is never shorter than the straight line
            walk = route(a, b, "walk")
            if walk is not None and walk[1] <= walk_cap:
                return walk[0], "walk"
        if max_walk_m is not None and not required:
            return None
        drive = route(a, b, "drive")
        return None if drive is None else (drive[0], "drive")

    def simulate(order: Sequence[Any]):
        now, here, travel, out, leave_by, arrival = start_min, start_point, 0, [], None, None
        for item in order:
            is_event = item is event
            got = leg(here, item.point, is_event or item.kind == "hotel")
            if got is None:
                return None
            minutes, mode = got
            arrive = now + minutes
            if is_event:
                if arrive > event.minute - buffer_min:
                    return None
                leave_by, arrival = event.minute - buffer_min - minutes, arrive
                out.append(Planned(event.key, event.title, event.minute, mode, minutes, leave_by))
                now = event.minute + event.visit_min
            else:
                start = _earliest(item, arrive, date, blocked, day_end_min)
                if start is None:
                    return None
                out.append(Planned(item.key, item.title, start, mode, minutes, start - minutes))
                now = start + item.visit_min
            here, travel = item.point, travel + minutes
        return out, travel, now, leave_by, arrival

    best, best_rank = None, None
    for count in range(len(stops) + 1):
        for chosen in permutations(stops, count):
            positions = range(count + 1) if event is not None else (None,)
            for at in positions:
                order = list(chosen) if at is None else list(chosen[:at]) + [event] + list(chosen[at:])
                got = simulate(order)
                if got is None:
                    continue
                hotel_first = at is None or any(s.kind == "hotel" for s in chosen[:at])
                rank = (sum(WEIGHT[s.kind] for s in chosen), hotel_first, -got[1], -got[2])
                if best_rank is None or rank > best_rank:
                    best, best_rank = (chosen, got), rank

    wants_hotel = any(s.kind == "hotel" for s in stops)
    if best is not None:
        chosen, (planned, travel, _end, leave_by, arrival) = best
        plan = DayPlan("ok", stops=planned, travel_min=travel, leave_by=leave_by, event_arrival=arrival)
        plan.skipped = [s for s in stops if s not in chosen]
        if wants_hotel and event is not None:
            keys = [p.key for p in planned]
            hotel = next(s for s in stops if s.kind == "hotel")
            if hotel.key not in keys:
                plan.status, plan.reason = "fallback", "hotel_dropped"
            elif keys.index(hotel.key) > keys.index(event.key):
                plan.status, plan.reason = "fallback", "hotel_after_event"
    else:
        plan = _event_only(stops, start_min, event, leg, date, blocked, day_end_min, start_point)

    _mark(plan, stops, event)
    return plan


def _event_only(stops, start_min, event, leg, date, blocked, day_end_min, start_point) -> DayPlan:
    """The event can't be reached `buffer` minutes early: go straight to it (and the hotel afterwards if it fits)."""
    direct = leg(start_point, event.point, True) if event is not None else None
    if direct is None:
        return DayPlan("impossible", "no_route", skipped=list(stops))
    minutes, mode = direct
    arrive = start_min + minutes
    plan = DayPlan("fallback", "event_tight" if arrive <= event.minute else "event_missed", travel_min=minutes,
                   leave_by=start_min, event_arrival=arrive)
    plan.stops = [Planned(event.key, event.title, event.minute, mode, minutes, start_min)]
    plan.skipped = list(stops)
    hotel = next((s for s in stops if s.kind == "hotel"), None)
    back = leg(event.point, hotel.point, True) if hotel is not None else None
    if back is not None:
        free = max(arrive, event.minute) + event.visit_min
        start = _earliest(hotel, free + back[0], date, blocked, day_end_min)
        if start is not None:
            plan.stops.append(Planned(hotel.key, hotel.title, start, back[1], back[0], start - back[0]))
            plan.skipped.remove(hotel)
            plan.travel_min += back[0]
    return plan


def _mark(plan: DayPlan, stops: Sequence[Stop], event: Optional[FixedEvent]) -> None:
    """Everything the plan does not really know."""
    plan.uncertain = ["route_estimate", "no_stairs_crowd_data"]
    if event is not None and not event.confirmed:
        plan.uncertain.append("event_time_unconfirmed")
    by_key = {s.key: s for s in stops}
    plan.unknown_hours = [p.title for p in plan.stops
                          if p.key in by_key and by_key[p.key].kind != "hotel" and by_key[p.key].hours is None]
    if plan.unknown_hours:
        plan.uncertain.append("hours_unknown")
