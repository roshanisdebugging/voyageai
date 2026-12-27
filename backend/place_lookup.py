"""
Shared Google look-ups by name: resolve() finds a named place near a destination (never a guess), find_stay_hotel()
finds one real hotel near a work / event trip's base area. Used by place_verify, open_places, budget_rebalance and
trip_purpose. Moved unchanged from plan_card_itinerary.py and purpose_plan.py when itinerary generation was removed.
Never logs a name, query or key.
"""
from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import pilgrimage


def _default_search(query: str):
    from places import search_places_detailed
    return search_places_detailed(query)


# Choosing among Google's results for a stop (never a guess):
#   1. only results within RESOLVE_RADIUS_KM of the destination's centre (25 km: Sarnath from Varanasi counts);
#   2. among those, the best name match (case and punctuation ignored, partial matches accepted, "Shri" /
#      "Temple" / "Mandir" ignored), ties broken by Google's own order;
#   3. no results, none within the radius, or no name match at all: unresolved, with that reason.
RESOLVE_RADIUS_KM = 25.0
NAME_MATCH_MIN = 0.5          # at least half of the stop name's words must match the result's name
_GENERIC_WORDS = {"shri", "sri", "shree", "sree", "the", "of", "and", "ji", "temple", "mandir", "mandiram"}


def _km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    from math import asin, cos, radians, sin, sqrt
    dlat, dlng = radians(lat2 - lat1), radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


def _fold(word: str) -> str:
    """Spelling variants of transliterated names: Vishwanath == Vishvanath, Dashashwamedh == Dasaswamedh."""
    w = word.replace("w", "v").replace("sh", "s").replace("aa", "a").replace("ee", "i").replace("oo", "u")
    return w


def _name_words(text: str) -> List[str]:
    words = [_fold(w) for w in pilgrimage.normalise(text).split()]
    kept = [w for w in words if w not in {_fold(g) for g in _GENERIC_WORDS}]
    return kept or words


def _alternatives(stop_name: str) -> List[str]:
    """'Sarnath (Dhamek Stupa and Archaeological Museum)' -> ['Sarnath', 'Dhamek Stupa', 'Archaeological Museum']."""
    main, _, rest = stop_name.partition("(")
    alts = [main.strip()]
    for part in re.split(r"\band\b|,|/|\)", rest):
        if part.strip():
            alts.append(part.strip())
    return [a for a in alts if a]


def _word_match(a: str, b: str) -> bool:
    return a == b or (min(len(a), len(b)) >= 5 and (a.startswith(b) or b.startswith(a)))


def name_score(stop_name: str, result_name: str) -> float:
    """0..1: the best share of a stop-name alternative's words found in the result's name."""
    got = _name_words(result_name)
    best = 0.0
    for alt in _alternatives(stop_name):
        want = _name_words(alt)
        if want:
            best = max(best, sum(1 for w in want if any(_word_match(w, g) for g in got)) / len(want))
    return best


def destination_centre(trip, city: str, search_fn: Callable = None) -> Optional[Tuple[float, float]]:
    """The trip destination's coordinates (from the wizard / Google); else one Google look-up of the city."""
    dest = (trip.destination or {}) if isinstance(trip.destination, dict) else {}
    try:
        return float(dest["latitude"]), float(dest["longitude"])
    except (KeyError, TypeError, ValueError):
        pass
    try:
        found = (search_fn or _default_search)(city)
        hit = (list(getattr(found, "results", None) or []) or [None])[0]
        return (float(hit["latitude"]), float(hit["longitude"])) if hit else None
    except Exception:
        return None


def resolve(name: str, city: str, search_fn: Callable = None,
            centre: Optional[Tuple[float, float]] = None,
            radius_km: float = RESOLVE_RADIUS_KM) -> Tuple[Optional[Dict[str, Any]], str]:
    """(place, why). place = {place_id, latitude, longitude, ambiguous} or None.
    why = ok | no_results | outside_radius | no_name_match | unavailable | error:<Class>.
    One Google search per call ("<name> <city>", the shared, ranked, India-only search).
    radius_km: card stops use RESOLVE_RADIUS_KM; place_verify passes a wider trip radius (its own distance check
    then flags a stop far from the rest of its day)."""
    search_fn = search_fn or _default_search
    try:
        found = search_fn(f"{name} {city}")
    except Exception as err:
        return None, f"error:{type(err).__name__}"
    if getattr(found, "unavailable", False):
        return None, "unavailable"
    ranked = []
    for rank, hit in enumerate(getattr(found, "results", None) or []):
        try:
            ranked.append((rank, hit, float(hit["latitude"]), float(hit["longitude"])))
        except (KeyError, TypeError, ValueError):
            continue
    if not ranked:
        return None, "no_results"
    if centre is not None:
        ranked = [r for r in ranked if _km(centre[0], centre[1], r[2], r[3]) <= radius_km]
        if not ranked:
            return None, "outside_radius"
    scored = [(name_score(name, str(r[1].get("name") or "")), r) for r in ranked]
    scored = [s for s in scored if s[0] >= NAME_MATCH_MIN]
    if not scored:
        return None, "no_name_match"
    score, (rank, hit, lat, lng) = max(scored, key=lambda s: (s[0], -s[1][0]))   # best name, then Google's order
    return {"place_id": hit.get("place_id") or hit.get("id"), "latitude": lat, "longitude": lng,
            "ambiguous": bool(getattr(found, "ambiguous", False)) or len(ranked) > 1}, "ok"


# ---------------------------------------------------------------- the stay hotel of a work / event trip

# planSlot marks a generic activity of a work / event / other trip: the stay, the event itself, a hotel-room session.
STAY, EVENT, WORK = "STAY", "EVENT", "WORK"
GENERIC_SLOTS = (STAY, EVENT, WORK)
STAY_RADIUS_KM = 3.0            # the hotel must be this close to the base area (not BASE_AREA_RADIUS_KM)
STAY_SEARCH_RADIUS_M = 3000     # the Google locationBias circle
STAY_MIN_REVIEWS = 20
_LODGING_TYPES = {"lodging", "hotel", "resort_hotel", "motel", "guest_house", "hostel", "bed_and_breakfast",
                  "extended_stay_hotel", "inn"}


def slot_of(act: Any) -> Optional[str]:
    slot = str(getattr(act, "planSlot", None) or "").strip().upper()
    return slot if slot in GENERIC_SLOTS else None


def applies(trip: Any) -> bool:
    from trip_purpose import is_focused
    return is_focused(getattr(trip, "purpose_type", None))


def area_of(trip: Any) -> Tuple[str, Optional[Tuple[float, float]], str]:
    """(area name, (lat, lng) or None, city) for the stay search and the fixed lines: the base area, else the
    destination."""
    from trip_lifecycle import clean_place_name
    from trip_purpose import base_area_coords
    area = getattr(trip, "base_area", None) if isinstance(getattr(trip, "base_area", None), dict) else None
    dest = trip.destination if isinstance(getattr(trip, "destination", None), dict) else {}
    city = clean_place_name(str(dest.get("city") or dest.get("name") or "").split(",")[0]) or ""
    if area and base_area_coords(area):
        return clean_place_name(area.get("name")) or city or "the city", base_area_coords(area), city
    try:
        coords = (float(dest["latitude"]), float(dest["longitude"]))
    except (KeyError, TypeError, ValueError):
        coords = None
    return clean_place_name(dest.get("name")) or city or "the city", coords, city


def _google_hotels(query: str, lat: float, lng: float, radius_m: float) -> List[Dict[str, Any]]:
    """ONE Places Text Search (New) call, type lodging, biased to the circle, with rating + review count."""
    from places import _run_sync
    from services.google_maps_service import GoogleCallCounter, text_search_places
    return _run_sync(text_search_places(query, counter=GoogleCallCounter(), included_type="lodging",
                                        bias=(lat, lng, radius_m), with_rating=True))


def find_stay_hotel(trip: Any, hotel_search: Callable = None) -> Optional[Dict[str, Any]]:
    """The best-rated real hotel within STAY_RADIUS_KM of the base area, or None (no result / failure)."""
    name, centre, city = area_of(trip)
    if centre is None:
        return None
    query = f"hotel near {name}, {city}" if city and city.lower() not in name.lower() else f"hotel near {name}"
    try:
        hits = (hotel_search or _google_hotels)(query, centre[0], centre[1], STAY_SEARCH_RADIUS_M) or []
    except Exception as err:       # quota / paused / network: the generic line stays
        print(f"[PURPOSE PLAN] stay=generic reason={type(err).__name__}", flush=True)
        return None
    best = None
    for h in hits:
        try:
            lat, lng = float(h["latitude"]), float(h["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        types = set(h.get("types") or [])
        rating, reviews = h.get("rating"), h.get("user_rating_count") or 0
        if not h.get("name") or not h.get("place_id") or (types and not types & _LODGING_TYPES):
            continue
        if not isinstance(rating, (int, float)) or reviews < STAY_MIN_REVIEWS or _km(centre[0], centre[1], lat, lng) > STAY_RADIUS_KM:
            continue
        if best is None or (rating, reviews) > (best[0], best[1]):
            best = (rating, reviews, {"place_id": str(h["place_id"])[:300], "name": str(h["name"])[:120],
                                      "address": str(h.get("display_name") or h.get("city") or "")[:200],
                                      "latitude": lat, "longitude": lng})
    return best[2] if best else None
