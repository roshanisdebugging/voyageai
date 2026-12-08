"""
The device's current city, offered as the starting city (never set without a yes).

coordinates -> reverse geocode (services.google_maps_service, cached 24 h) -> a city NAME -> the same place search a
spoken starting city goes through (voice/draft.py), so the result is a normal place reference with an id.
A village or small locality is replaced by its district. Anything doubtful returns None. Nothing here stores or logs
the position or the city.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Optional, Tuple

from trip_lifecycle import clean_place_name
from voice import draft as D

SMALL_LOCALITY_KM = 8.0     # viewport diagonal: Indian villages measure 3-6 km, Siliguri 18 km, Kolkata 39 km
MAX_FROM_DEVICE_KM = 150.0  # a search hit farther than this is a same-named place elsewhere
_DISTRICT_SUFFIX = re.compile(r"\s+(district|division|urban|rural|suburban|metropolitan)$", re.IGNORECASE)


def _reverse(lat: float, lng: float) -> Dict[str, Any]:
    from places import _run_sync
    from services.google_maps_service import reverse_geocode
    return _run_sync(reverse_geocode(lat, lng))


def candidate_names(geo: Dict[str, Any]) -> list:
    """City names to try, best first. A small locality gives way to its district."""
    city = geo.get("city") if geo.get("city") != "Current Location" else None
    district = _DISTRICT_SUFFIX.sub("", geo.get("district") or "") or None
    size = geo.get("locality_km")
    if district is None:
        names = [city] if size is None or size >= SMALL_LOCALITY_KM else []
    elif size is not None and size >= SMALL_LOCALITY_KM:
        names = [city, district]
    else:
        names = [district]
    return [n for n in dict.fromkeys(names) if clean_place_name(n)]


def current_city(position: Tuple[float, float], find_place_fn=None, reverse_fn=None) -> Optional[Dict[str, Any]]:
    """(lat, lng) -> the place reference of the city or district there, or None. Never raises."""
    from budget_guard import travel_km
    from places import in_india
    try:
        lat, lng = float(position[0]), float(position[1])
        if not in_india(lat, lng):
            return None
        if find_place_fn is None:
            from voice.tools.lookups import find_place as find_place_fn
        geo = (reverse_fn or _reverse)(lat, lng)
        state = geo.get("state")
        for name in candidate_names(geo):
            hit = find_place_fn(f"{name}, {state}" if state and state.lower() != name.lower() else name)
            if not hit:
                continue
            ref = D.place_ref(hit, name)
            if D.name_matches(name, ref) and travel_km((lat, lng), ref) <= MAX_FROM_DEVICE_KM:
                return ref
    except Exception as err:
        print(f"[ORIGIN SUGGEST] skipped: {type(err).__name__}", flush=True)   # never the position or the city
    return None
