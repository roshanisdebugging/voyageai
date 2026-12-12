"""
Step 3 look-ups (voicefirst.md "Step 3 in detail"). Read-only: nothing here changes data.

- search_place(query)            India-only map search, top result -> ui_action map_focus
- list_my_trips(user_id, ...)    the user's own trips, upcoming first
- open_trip(user_id, ...)        match the user's own trips in code; one -> open it, several -> ask

Every function takes the user_id from the server-side session, never from the model, and every trip
comes from a query filtered by that user_id. Trip IDs the model might send are never used.
Replies are templates ("hi" = Roman Hinglish, "en" = English). No logging of user words here.
"""
from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from datetime import date
from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

from voice.bn_words import BN_MONTHS
from voice.lang_packs import data, fn, lt
from voice.languages import AND_WORD, OR_WORD, screen_lang, tkey

MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
             "October", "November", "December"]
MONTH_ALIASES = {m.lower(): i + 1 for i, m in enumerate(MONTHS_EN)}
MONTH_ALIASES.update({m[:3].lower(): i + 1 for i, m in enumerate(MONTHS_EN)})
MONTH_ALIASES.update({"sept": 9, "janvari": 1, "farvari": 2, "march": 3, "aprail": 4, "mai": 5, "joon": 6, "julai": 7,
                      "agast": 8, "sitambar": 9, "aktubar": 10, "navambar": 11, "disambar": 12})
OPEN_STATUSES = {"PLANNING", "UPCOMING", "ACTIVE"}
MAX_SPOKEN_TRIPS = 3


@dataclass
class ToolResult:
    reply_text: str
    ui_actions: List[Dict[str, Any]] = field(default_factory=list)
    action: str = "reply"
    error_code: Optional[str] = None
    pending_actions: List[Dict[str, Any]] = field(default_factory=list)  # run only after "haan" / "yes"
    google_calls: Optional[int] = None   # Google requests this tool made (logs only)
    note: Optional[str] = None           # small on-screen text, never spoken (e.g. Google's route warning)
    note_attribution: Optional[str] = None   # "Google Maps" when the note is Google Maps content
    place: Optional[Dict[str, Any]] = None  # step 5: the place found (so "yeh jagah save karo" knows it)


# ---------------- search a place on the map

MAPS_UNAVAILABLE = {"hi": "Map search abhi available nahi hai.", "en": "Map search isn't available right now.", "bn": "ম্যাপ সার্চ এখন পাওয়া যাচ্ছে না।"}


INDIAN_STATES = {
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana",
    "himachal pradesh", "jharkhand", "karnataka", "kerala", "madhya pradesh", "maharashtra", "manipur", "meghalaya",
    "mizoram", "nagaland", "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana", "tripura",
    "uttar pradesh", "uttarakhand", "west bengal", "delhi", "jammu and kashmir", "ladakh", "puducherry", "chandigarh",
    "andaman and nicobar islands", "lakshadweep", "dadra and nagar haveli and daman and diu",
}


def city_state(hit: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    """City and state from the search result's address ("..., Agra, Uttar Pradesh, India")."""
    text = hit.get("city") or hit.get("region") or hit.get("displayName") or ""
    parts = [p.strip() for p in str(text).split(",") if p.strip()]
    if parts and parts[-1].lower() == "india":
        parts = parts[:-1]
    state = city = None
    if parts and parts[-1].lower() in INDIAN_STATES:
        state = parts[-1]
        parts = parts[:-1]
    if parts:
        city = re.sub(r"\s+\d{6}$", "", parts[-1]).strip() or None  # drop a PIN code
    if city and state and city.lower() == state.lower():
        city = None
    return city, state


def _where(name: str, city: Optional[str], state: Optional[str]) -> str:
    """'Agra, Uttar Pradesh' / 'Jaipur' / '' (never repeats the place's own name)."""
    bits = [b for b in (city, state) if b and b.lower() != name.lower()]
    return ", ".join(bits)


def search(query: str, search_fn=None):
    """The shared place search (places.search_places: Google, ranked, India only), as a PlaceSearch.
    A plain list (a test's search_fn) is ranked the same way."""
    import places
    fn = search_fn or places.search_places
    try:
        results = fn(query) or []
    except places.MapSearchUnavailable as err:
        return places.PlaceSearch(unavailable=True, google_calls=err.google_calls)
    except Exception:
        results = []
    if isinstance(results, places.PlaceResults):
        return places.PlaceSearch(results=list(results), ambiguous=results.ambiguous, choices=list(results.choices),
                                  google_calls=results.google_calls)
    found = places.rank_places(query, list(results)) if results else places.PlaceSearch()
    found.google_calls = None   # unknown for a plain list
    return found


def find_place(query: str, search_fn=None) -> Optional[Dict[str, Any]]:
    """Top India result of the shared search, or None."""
    found = search(query, search_fn)
    return found.results[0] if found.results else None


def _label(hit: Dict[str, Any], with_place: bool) -> str:
    name = str(hit.get("name") or "").strip()[:40]
    if not with_place:
        return name
    city, state = city_state(hit)
    where = next((w for w in (city, state) if w and w.lower() != name.lower()), None)
    return f"{name}, {where}" if where else name


def _choice_reply(choices: List[Dict[str, Any]], lang: str) -> str:
    """'Charminar ya Masjid Char Minar?' (city added only when two names are the same)."""
    names = [str(c.get("name") or "").strip().lower() for c in choices]
    labels = [_label(c, names.count(n) > 1) for c, n in zip(choices, names)]
    sep = OR_WORD[tkey(lang)]
    joined = labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + sep + labels[-1]
    return lt("lookups.choice_reply.1", lang, {"hi": f"{joined}?", "en": f"Did you mean {joined}?", "bn": f"আপনি কি {joined} বলছেন?"}, joined=joined)


def search_place(query: str, lang: str, show: bool = True, search_fn=None) -> ToolResult:
    """
    show=True  ("Hawa Mahal dikhao"): open the map at once; reply names city/state.
    show=False ("Taj Mahal kahan hai"): answer with city/state and ask "Map par dikhaun?"; the map actions
               are returned as pending_actions and run only after "haan" / "yes" (voice/agent.py).
    """
    q = (query or "").strip()[:120]
    if len(q) < 2:
        return ToolResult(lt("lookups.search_place.1", lang, {"hi": "Kaunsi jagah?", "en": "Which place?", "bn": "কোন জায়গা?"}), action="reply", error_code="no_query")
    found = search(q, search_fn)
    calls = found.google_calls
    if found.unavailable:
        return ToolResult(MAPS_UNAVAILABLE[lang], action="map_unavailable", error_code="maps_unavailable",
                          google_calls=calls)
    if not found.results:
        return ToolResult(lt("lookups.search_place.2", lang, {"hi": "Yeh jagah nahi mili.", "en": "I couldn't find that place.", "bn": "জায়গাটা খুঁজে পেলাম না।"}),
                          action="map_focus_none", error_code="not_found", google_calls=calls)
    if found.ambiguous and len(found.choices) > 1:
        # Never pick a shop, or one of two equally likely landmarks, by default: ask a short choice.
        return ToolResult(_choice_reply(found.choices, lang), action="place_ask", error_code="ambiguous",
                          google_calls=calls)
    top = found.results[0]
    if found.ambiguous:
        # The only result is a shop/unknown place: say what was found and show it only after "haan".
        show = False
    name = (top.get("name") or q)[:120]
    city, state = city_state(top)
    where = _where(name, city, state)
    focus = {"type": "map_focus", "lat": float(top["latitude"]), "lng": float(top["longitude"]), "name": name}
    if top.get("place_id") or top.get("id"):
        focus["place_id"] = str(top.get("place_id") or top.get("id"))[:300]
    actions = [focus, {"type": "navigate", "to": "/map"}]
    # Step 5: the place found, so "yeh jagah save karo" knows it
    place_info = {"place_id": focus.get("place_id"), "name": name, "address": ", ".join(x for x in (city, state) if x)}
    found = {"place_id": focus.get("place_id"), "name": name, "address": ", ".join(x for x in (city, state) if x)}
    if show:
        label = f"{name}, {city}" if city and city.lower() != name.lower() else name
        reply = lt("lookups.search_place.3", lang, {"hi": f"{label}: map par dikha diya.", "en": f"Showing {label} on the map.", "bn": f"{label} ম্যাপে দেখাচ্ছি।"}, label=label)
        return ToolResult(reply, ui_actions=actions, action="map_focus", google_calls=calls, place=place_info)
    if where:
        reply = lt("lookups.search_place.4", lang, {"hi": f"{name} {where} mein hai. Map par dikhaun?", "en": f"{name} is in {where}. Shall I show it on the map?", "bn": f"{name} {where}-এ আছে। ম্যাপে দেখাব?"}, name=name, where=where)
    else:
        reply = lt("lookups.search_place.5", lang, {"hi": f"{name} mil gaya. Map par dikhaun?", "en": f"I found {name}. Shall I show it on the map?", "bn": f"{name} পেয়েছি। ম্যাপে দেখাব?"}, name=name)
    return ToolResult(reply, action="where", pending_actions=actions, google_calls=calls, place=place_info)


# ---------------- category near a place ("Hawa Mahal ke paas achha restaurant dikhao")

NEARBY_SPOKEN = 3     # at most three names are spoken; the map shows up to places.CATEGORY_RESULTS


def _names(results: List[Dict[str, Any]]) -> str:
    names = [str(r.get("name") or "")[:60] for r in results[:NEARBY_SPOKEN] if r.get("name")]
    return ", ".join(names)


def _pin_category(gtype: Optional[str], types: Any) -> str:
    """The map pin's category word (the app maps it to sights / food / hotels / experiences)."""
    import places
    for t in types or []:
        if isinstance(t, str) and t not in places.GENERIC_TYPES:
            return t[:40]
    return (gtype or "sights")[:40]


def _spoken_near(near: str, results: List[Dict[str, Any]]) -> str:
    """'Hawa Mahal Jaipur' -> 'Hawa Mahal' when the results are in Jaipur (the city is said by the places anyway).
    Only a trailing word (or two, "New Delhi") that is a whole part of a result's address, and only once: a word
    that merely occurs in an address ("Mahal" in "Hawa Mahal Rd") stays."""
    words = near.split(",")[0].split()
    parts = {p.strip().lower() for r in results[:3]
             for p in str(r.get("city") or r.get("displayName") or "").split(",")}
    for n in (2, 1):
        if len(words) > n and " ".join(words[-n:]).lower() in parts:
            return " ".join(words[:-n])
    return " ".join(words)


def rough_distance(meters: float, lang: str) -> str:
    """Straight-line distance for speech: "lagbhag 1.2 kilometer" / "lagbhag 400 meter" / "about 1.2 km"."""
    if meters < 1000:
        m = max(50, int(round(meters / 50.0) * 50))
        return lt("lookups.rough_distance.1", lang, {"hi": f"lagbhag {m} meter", "en": f"about {m} metres", "bn": f"প্রায় {m} মিটার"}, m=m)
    km = meters / 1000.0
    txt = f"{km:.1f}".rstrip("0").rstrip(".") if km < 10 else str(round(km))
    return lt("lookups.rough_distance.2", lang, {"hi": f"lagbhag {txt} kilometer", "en": f"about {txt} km", "bn": f"প্রায় {txt} কিলোমিটার"}, txt=txt)


# search_nearby's spoken lines. {where}: WHERE_NEAR / WHERE_HERE; {Where} / {Plural}: the same, first letter upper.
WHERE_NEAR = {"hi": "{spoken} ke paas", "en": "near {spoken}", "bn": "{spoken}-এর কাছে"}
WHERE_HERE = {"hi": "aapke aaspas", "en": "around you", "bn": "আপনার আশেপাশে"}
NEARBY_NONE = {"hi": "{Where} koi {plural} nahi mile.", "en": "I couldn't find {plural} {where}.",
               "bn": "{where} কোনো {plural} পেলাম না।"}
NEARBY_TITLE = {"hi": "{Where} {plural}", "en": "{Plural} {where}"}          # on screen (hi / en only)
NEARBY_FOUND = {"hi": "{Where} ye {plural} mile: {names}. Map par dikha diye.",
                "en": "{Plural} {where}: {names}. Showing them on the map.",
                "bn": "{where} এই {Plural} পেলাম: {names}। ম্যাপে দেখাচ্ছি।"}


def rank_for_speech(results: List[Dict[str, Any]], origin: Optional[Tuple[float, float]], match_types) -> List[Dict[str, Any]]:
    """Places of the asked kind first; then by rating and distance (rating minus 0.3 per km from the origin; unrated
    places count as 0). Without an origin, rating only. Stable: Google's order breaks ties. Adds distance_m when known."""
    from places import haversine_meters
    for r in results:
        if origin:
            r["distance_m"] = haversine_meters(origin[0], origin[1], float(r["latitude"]), float(r["longitude"]))
        else:
            r.pop("distance_m", None)   # no origin: no distance (never one left over from another search)

    def key(r):
        matches = not match_types or bool(set(r.get("types") or []) & set(match_types))
        rating = float(r["rating"]) if isinstance(r.get("rating"), (int, float)) else 0.0
        km = (r.get("distance_m") or 0) / 1000.0 if origin else 0.0
        return (0 if matches else 1, -(rating - 0.3 * km))
    return sorted(results, key=key)


def search_nearby(category: Optional[str], near: Optional[str], lang: str, *, near_me: bool = False, query: str = "",
                  user_id: Optional[str] = None, trip_id: Optional[str] = None,
                  origin: Optional[Tuple[float, float]] = None, search_fn=None) -> ToolResult:
    """
    "Howrah ke paas achha restaurant", "Hawa Mahal ke paas cafe", "mere aaspas khane ki achhi jagah", "achha restaurant
    dikhao". Where:
      1. a place the user said (near = X): "restaurants near X" - X wins over the device location. An open trip's
         destination is only a soft hint for an ambiguous X (a 50 km locationBias), never added to the query.
      2. "mere aaspas" / "near me" (near_me) or no place at all: the device location sent with this turn (3 km bias).
         No location -> ONE short question ("Kahan ke paas dekhun?"). The trip destination is never the default.
    ONE Google Text Search call (places.search_category), no Place Details. Map: up to 6 markers. Speech: at most three
    names, ranked by rating and distance, with a rough straight-line distance when the origin is the device.
    """
    import places
    cat = (category or "").strip()[:60]
    if len(cat) < 2:
        return ToolResult(lt("lookups.search_nearby.1", lang, {"hi": "Kya dhoondhun? Jaise restaurant, cafe ya hotel.",
                           "en": "What should I look for? A restaurant, cafe or hotel?", "bn": "কী খুঁজব? রেস্টুরেন্ট, ক্যাফে নাকি হোটেল?"}),
                          action="reply", error_code="no_category")
    near_q = (near or "").strip()[:100] or None
    if near_q and _norm_words(near_q) in NEAR_ME_WORDS:
        near_q, near_me = None, True          # the model wrote "me" / "here" as the place
    device = (float(origin[0]), float(origin[1])) if origin else None
    if near_q:
        trip_dest = _trip_destination(user_id, trip_id)
        hint = (float(trip_dest["latitude"]), float(trip_dest["longitude"])) if trip_dest else None
        found = (search_fn or places.search_category)(cat, near=near_q, area=None, bias=hint,
                                                      bias_radius_m=places.TRIP_HINT_RADIUS_M)
        speech_origin = None                   # X's own position isn't known without a second call
    else:
        if not device:
            return ToolResult(lt("lookups.search_nearby.2", lang, {"hi": "Kahan ke paas dekhun?", "en": "Near which place should I look?", "bn": "কোন জায়গার কাছে খুঁজব?"}),
                              action="reply", error_code="no_area")
        found = (search_fn or places.search_category)(cat, near=None, area=None, bias=device,
                                                      bias_radius_m=places.NEAR_BIAS_RADIUS_M)
        speech_origin = device
    calls = found.google_calls
    gtype, match, plural = places.category_info(cat)
    k = tkey(lang)
    if near_q:
        spoken = _spoken_near(near_q, found.results)
        where = WHERE_NEAR[k].format(spoken=spoken)
    else:
        where = WHERE_HERE[k]
    Where, Plural = where[:1].upper() + where[1:], plural[:1].upper() + plural[1:]
    if found.unavailable:
        return ToolResult(MAPS_UNAVAILABLE[lang], action="map_unavailable", error_code="maps_unavailable",
                          google_calls=calls)
    if not found.results:
        return ToolResult(NEARBY_NONE[k].format(Where=Where, where=where, plural=plural),
                          action="nearby_none", error_code="not_found", google_calls=calls)
    from restaurant_ranking import FOOD_TYPES, rank_food, resolve_diet
    if FOOD_TYPES.intersection(match):
        diet = resolve_diet(user_id, trip_id, query or cat)
        candidates = [dict(p) for p in found.results if not p.get("types") or set(p["types"]).intersection(match)]
        if speech_origin:
            for p in candidates:
                p["distance_m"] = places.haversine_meters(*speech_origin, p["latitude"], p["longitude"])
        ranked = rank_food(candidates, diet)[:places.CATEGORY_RESULTS]
        if not ranked:
            return ToolResult(NEARBY_NONE[k].format(Where=Where, where=where, plural=plural),
                              action="nearby_none", error_code="not_found", google_calls=calls)
    else:
        ranked = rank_for_speech(list(found.results), speech_origin, match)
    shown = []
    for r in ranked:
        item = {"name": str(r.get("name") or "")[:120], "lat": float(r["latitude"]), "lng": float(r["longitude"]),
                "category": _pin_category(gtype, r.get("types"))}
        if r.get("checkMenu"):
            item["checkMenu"] = True
        pid = str(r.get("place_id") or r.get("id") or "")
        if pid:
            item["place_id"] = pid[:300]
        if isinstance(r.get("rating"), (int, float)):
            item["rating"] = round(float(r["rating"]), 1)
        address = r.get("city") or r.get("displayName")
        if address:
            item["address"] = str(address)[:200]
        shown.append(item)
    # the map panel's title is on screen: English for Bengali (the app's written screens are English)
    sk = screen_lang(lang)
    s_where = WHERE_NEAR[sk].format(spoken=spoken) if near_q else WHERE_HERE[sk]
    title = NEARBY_TITLE[sk].format(Where=s_where[:1].upper() + s_where[1:], where=s_where, plural=plural,
                                    Plural=Plural)[:80]
    actions = [{"type": "map_results", "title": title, "places": shown}, {"type": "navigate", "to": "/map"}]
    spoken_items = []
    for r in ranked[:NEARBY_SPOKEN]:
        name = str(r.get("name") or "")[:60]
        if r.get("distance_m") is not None:
            name = f"{name}, {rough_distance(r['distance_m'], lang)}"
        spoken_items.append(name)
    sep = "; " if speech_origin else ", "
    names = sep.join(spoken_items)
    reply = NEARBY_FOUND[k].format(Where=Where, where=where, plural=plural, Plural=Plural, names=names)
    if any(p.get("checkMenu") for p in ranked[:NEARBY_SPOKEN]):
        reply += {"en": " Please check the menu as some dietary options are unconfirmed.",
                  "hi": " कुछ जगहों के खाने की पुष्टि नहीं हुई है, मेन्यू देख लें।",
                  "bn": " কিছু জায়গার খাবারের তথ্য নিশ্চিত নয়, মেনু দেখে নিন।"}[lang]
    return ToolResult(reply, ui_actions=actions, action="map_results", google_calls=calls)


# The place words that mean "here" (the model sometimes puts them in `near`).
NEAR_ME_WORDS = {"me", "here", "near me", "nearby", "my location", "current location", "mere aaspas", "mere paas",
                 "yahan", "yahan ke paas", "yahin", "aaspas", "paas mein", "around me", "mere aas paas", "aas paas"}


def _norm_words(s: str) -> str:
    return " ".join(re.sub(r"[^a-z ]", " ", (s or "").lower()).split())


# ---------------- travel time (Google Routes API via routes_service)

TRAVEL_MODES = {"drive": "drive", "car": "drive", "cab": "drive", "taxi": "drive",
                "two_wheeler": "two_wheeler", "bike": "two_wheeler", "scooty": "two_wheeler", "scooter": "two_wheeler",
                "walk": "walk", "walking": "walk", "paidal": "walk"}
MODE_WORDS = {"hi": {"drive": "car se", "two_wheeler": "bike se", "walk": "paidal"},
              "en": {"drive": "by car", "two_wheeler": "by bike", "walk": "on foot"},
              "bn": {'drive': "গাড়িতে",
                     'two_wheeler': "বাইকে",
                     'walk': "হেঁটে"}}
ROUTE_UNAVAILABLE = {"hi": "Route abhi available nahi hai.", "en": "Routes aren't available right now.", "bn": "রুট এখন পাওয়া যাচ্ছে না।"}


ROUTE_NONE_STRAIGHT = {"hi": "{unavailable} Seedhi doori {straight} hai.",
                       "en": "{unavailable} In a straight line it's {straight}.",
                       "bn": "{unavailable} সোজাসুজি দূরত্ব {straight}।"}
TRAVEL_REPLY = {"hi": "{name} aapki location se {dist} hai, {words} {dur}.",
                "en": "{name} is {dist} from your location, {dur} {words}.",
                "bn": "{name} আপনার লোকেশন থেকে {dist}, {words} {dur} লাগবে।"}


def travel_mode(raw: Any) -> str:
    return TRAVEL_MODES.get(str(raw or "").strip().lower().replace(" ", "_"), "drive")


def spoken_distance(meters: float) -> str:
    """"850 m" / "6.8 km" / "240 km" (same in Hinglish and English)."""
    if meters < 1000:
        return f"{int(round(meters / 10.0) * 10)} m"
    km = meters / 1000.0
    return f"{km:.1f} km" if km < 10 else f"{round(km)} km"


def spoken_duration(seconds: float, lang: str) -> str:
    """"22 minute" / "1 ghanta 5 minute" (hi), "22 minutes" / "1 hour 5 minutes" (en)."""
    mins = max(1, int(round(seconds / 60.0)))
    h, m = divmod(mins, 60)
    if (hook := fn("lookups.spoken_duration", lang)) is not None:
        return hook(mins, h, m)
    if lang == "hi":
        hours = f"{h} ghanta" if h == 1 else f"{h} ghante"
        return f"{mins} minute" if not h else (hours + (f" {m} minute" if m else ""))
    if lang == "bn":
        return f"{mins} মিনিট" if not h else (f"{h} ঘণ্টা" + (f" {m} মিনিট" if m else ""))
    if not h:
        return f"{mins} minute" + ("s" if mins != 1 else "")
    return f"{h} hour" + ("s" if h != 1 else "") + (f" {m} minute" + ("s" if m != 1 else "") if m else "")


# Travel time origin rules (same numbers as the app's deviceLocationLogic.ts)
LOCATION_MAX_ACCURACY_M = 1000   # worse than this: not a usable origin
HERE_M = 150                     # closer than this: "you're here", no route call
FAR_AWAY_M = 300_000             # farther than this: straight-line only, no route call
NO_LOCATION = {"hi": "Aapki location nahi mili, location on kijiye.",
               "en": "I couldn't get your location. Please turn location on.", "bn": "আপনার লোকেশন পাওয়া গেল না। লোকেশন চালু করুন।"}


def get_travel_time(place: Optional[str], mode: Any, lang: str, user_id: Optional[str] = None,
                    trip_id: Optional[str] = None, origin: Optional[Tuple[float, float]] = None,
                    search_fn=None, route_fn=None) -> ToolResult:
    """
    "Hawa Mahal kitni door hai" -> "Hawa Mahal yahan se 6.8 km hai, car se 22 minute."
    Destination: the shared place search (landmark-first). Origin: ONLY the device's current location sent by the app
    with this turn (accuracy 1 km or better). Never the trip destination, a hotel or a previous activity: without a
    usable location it asks to turn location on and makes no route call. Over 300 km: straight-line only, no route
    call; under 150 m: "you're here". Read-only; logs nothing about places.
    """
    from places import haversine_meters
    from services.routes_service import RouteNotFound, RouteUnavailable
    q = (place or "").strip()[:120]
    if len(q) < 2:
        return ToolResult(lt("lookups.get_travel_time.1", lang, {"hi": "Kahan tak ki doori?", "en": "Distance to which place?", "bn": "কোন জায়গা পর্যন্ত দূরত্ব?"}), action="reply", error_code="no_query")
    if not origin:
        return ToolResult(NO_LOCATION[lang], action="travel_time", error_code="no_origin")
    o_lat, o_lng = float(origin[0]), float(origin[1])
    mode = travel_mode(mode)
    found = search(q, search_fn)
    calls = found.google_calls
    if found.unavailable:
        return ToolResult(MAPS_UNAVAILABLE[lang], action="travel_time", error_code="maps_unavailable", google_calls=calls)
    if not found.results:
        return ToolResult(lt("lookups.get_travel_time.2", lang, {"hi": "Yeh jagah nahi mili.", "en": "I couldn't find that place.", "bn": "জায়গাটা খুঁজে পেলাম না।"}),
                          action="travel_time", error_code="not_found", google_calls=calls)
    if found.ambiguous and len(found.choices) > 1:
        return ToolResult(_choice_reply(found.choices, lang), action="place_ask", error_code="ambiguous", google_calls=calls)
    dest = found.results[0]
    name = str(dest.get("name") or q)[:60]

    d_lat, d_lng = float(dest["latitude"]), float(dest["longitude"])
    straight_m = haversine_meters(o_lat, o_lng, d_lat, d_lng)
    straight = spoken_distance(straight_m)
    if straight_m < HERE_M:
        return ToolResult(lt("lookups.get_travel_time.3", lang, {"hi": f"Aap {name} par hi hain.", "en": f"You're at {name}.", "bn": f"আপনি {name}-এই আছেন।"}, name=name),
                          action="travel_time", google_calls=calls)
    if straight_m > FAR_AWAY_M:
        km = round(straight_m / 1000)
        return ToolResult(lt("lookups.get_travel_time.4", lang, {"hi": f"Aap {name} se door hain, seedhi doori {km} km hai.",
                           "en": f"You're far from {name}: {km} km in a straight line.", "bn": f"আপনি {name} থেকে অনেক দূরে, সোজাসুজি {km} কিলোমিটার।"}, name=name, km=km),
                          action="travel_time", error_code="far_away", google_calls=calls)

    if route_fn is None:
        from places import _run_sync
        from services.routes_service import compute_route

        def route_fn(*a, **k):
            return _run_sync(compute_route(*a, **k))
    try:
        route = route_fn(o_lat, o_lng, d_lat, d_lng, mode, user_id=user_id)
    except RouteUnavailable:
        reply = ROUTE_NONE_STRAIGHT[tkey(lang)].format(unavailable=ROUTE_UNAVAILABLE[tkey(lang)], straight=straight)
        return ToolResult(reply, action="travel_time", error_code="routes_unavailable", google_calls=calls)
    except (RouteNotFound, ValueError):
        reply = lt("lookups.get_travel_time.5", lang, {"hi": f"Wahan tak ka route nahi mila. Seedhi doori {straight} hai.",
                 "en": f"I couldn't find a route there. In a straight line it's {straight}.", "bn": f"ওখানে যাওয়ার রুট পেলাম না। সোজাসুজি দূরত্ব {straight}।"}, straight=straight)
        return ToolResult(reply, action="travel_time", error_code="no_route", google_calls=calls)
    if calls is not None and not route.get("cached"):
        calls += 1
    dist, dur = spoken_distance(route["distance_m"]), spoken_duration(route["duration_s"], lang)
    words = MODE_WORDS[lang][mode]
    reply = TRAVEL_REPLY[tkey(lang)].format(name=name, dist=dist, words=words, dur=dur)
    # Google's route warning (walk / bike) goes on screen, not in the spoken reply.
    note = route.get("warning") if mode != "drive" else None
    return ToolResult(reply, action="travel_time", google_calls=calls, note=note,
                      note_attribution="Google Maps" if note else None)


# ---------------- weather (Open-Meteo via weather_service)

DAY_WORDS = {"today": 0, "aaj": 0, "tomorrow": 1, "kal": 1, "day_after_tomorrow": 2, "parso": 2, "parson": 2,
             "আজ": 0, "আজকে": 0, "কাল": 1, "কালকে": 1, "আগামীকাল": 1, "পরশু": 2, "পরশুদিন": 2}   # Bengali (beta)


RAIN_CHANCE = {"hi": "baarish ka {p}% chance hai", "en": "{p}% chance of rain", "bn": "বৃষ্টির সম্ভাবনা {p}%"}
TEMP_HIGH = {"hi": "high {t}°C", "en": "high {t}°C", "bn": "সর্বোচ্চ তাপমাত্রা {t}°C"}
WEATHER_REPLY = {"hi": "{when} {name} mein {parts}.", "en": "{when} in {name}: {parts}.", "bn": "{when} {name}-এ {parts}।"}
# Item 4: a short judgement before the data, ONLY from the forecast numbers (get_weather ask=rain_yes_no / go_ok).
# ask=plain (the default) adds nothing: the reply stays exactly as before.
WEATHER_ASKS = ("plain", "rain_yes_no", "go_ok")
RAIN_YES_MIN, RAIN_MAYBE_MIN = 50, 30          # rain_yes_no: >= 50% yes, 30-49% maybe, < 30% no
GO_RAIN_MAX_OK, GO_RAIN_HIGH = 30, 60          # go_ok: < 30% (and 10-38 °C) fine; >= 60% rain likely
GO_HOT_ABOVE_C, GO_COLD_BELOW_C = 38, 10
WEATHER_JUDGEMENT = {
    "rain_yes": {"hi": "Haan, baarish ho sakti hai.", "en": "Yes, rain is likely.", "bn": "হ্যাঁ, বৃষ্টি হতে পারে।"},
    "rain_maybe": {"hi": "Shayad, baarish ho sakti hai.", "en": "Maybe, it could rain.", "bn": "হয়তো, বৃষ্টি হতে পারে।"},
    "rain_no": {"hi": "Nahi, baarish ki ummeed kam hai.", "en": "No, rain is unlikely.", "bn": "না, বৃষ্টির সম্ভাবনা কম।"},
    "go_fine": {"hi": "Haan, mausam theek hai.", "en": "Yes, the weather looks fine.", "bn": "হ্যাঁ, আবহাওয়া ঠিক আছে।"},
    "go_rain": {"hi": "Baarish ka chance zyada hai.", "en": "There's a high chance of rain.", "bn": "বৃষ্টির সম্ভাবনা বেশি।"},
    "go_hot": {"hi": "Bahut garmi hogi.", "en": "It will be very hot.", "bn": "খুব গরম হবে।"},
    "go_cold": {"hi": "Kaafi thand hogi.", "en": "It will be quite cold.", "bn": "বেশ ঠান্ডা হবে।"},
    "go_okay": {"hi": "Mausam theek-thaak hai.", "en": "The weather is okay.", "bn": "আবহাওয়া মোটামুটি ঠিক আছে।"},
}


def weather_judgement(ask: Optional[str], rain: Optional[float], high: Optional[float]) -> Optional[str]:
    """The judgement key for the asked question, from the numbers only; None = say nothing extra (plain, or the
    number the question needs is missing: never guess)."""
    if ask == "rain_yes_no":
        if rain is None:
            return None
        r = round(rain)
        return "rain_yes" if r >= RAIN_YES_MIN else "rain_maybe" if r >= RAIN_MAYBE_MIN else "rain_no"
    if ask == "go_ok":
        if rain is None or high is None:
            return None
        r, t = round(rain), round(high)
        if r >= GO_RAIN_HIGH:
            return "go_rain"
        if t > GO_HOT_ABOVE_C:
            return "go_hot"
        if t < GO_COLD_BELOW_C:
            return "go_cold"
        return "go_fine" if r < GO_RAIN_MAX_OK else "go_okay"
    return None


def resolve_day(day: Any, today: date) -> Optional[date]:
    if day is None or day == "":
        return today
    s = str(day).strip().lower().replace(" ", "_")
    if s in DAY_WORDS:
        return today + timedelta(days=DAY_WORDS[s])
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None


def _day_words(d: date, today: date, lang: str) -> str:
    diff = (d - today).days
    names = data("lookups.day_words.1", lang, {"hi": {0: "Aaj", 1: "Kal", 2: "Parso"}, "en": {0: "Today", 1: "Tomorrow", 2: "The day after tomorrow"},
                                                     "bn": {0: "আজ",
                                                            1: "কাল",
                                                            2: "পরশু"}})
    if diff in names:
        return names[diff]
    k = tkey(lang)
    month_name = fn("lookups.month_name", lang)      # a language added by a pack
    mon = month_name(d.month) if month_name else (BN_MONTHS[d.month - 1] if k == "bn" else MONTHS_EN[d.month - 1][:3])
    return DAY_ON[k].format(day=d.day, mon=mon)


DAY_ON = {"hi": "{day} {mon} ko", "en": "On {day} {mon}", "bn": "{day} {mon}"}


def _trip_destination(user_id: Optional[str], trip_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """The open trip's destination, re-checked against the session user (never trusted from the model)."""
    if not (user_id and trip_id):
        return None
    try:
        from database import get_db_context
        from ownership import find_owned_trip
        with get_db_context() as db:
            trip = find_owned_trip(db, trip_id, user_id)
            if not trip:
                return None
            d = json.loads(trip.destination_json or "{}")
            if d.get("latitude") is None or d.get("longitude") is None:
                return None
            return {"name": (d.get("name") or trip.title or "").split(",")[0], "latitude": d["latitude"], "longitude": d["longitude"]}
    except Exception:
        return None


def get_weather(place: Optional[str], day: Any, lang: str, user_id: Optional[str] = None, trip_id: Optional[str] = None,
                search_fn=None, forecast_fn=None, ask: Optional[str] = None) -> ToolResult:
    """Real forecast (Open-Meteo, up to 16 days) for a named place, or the open trip's destination.
    ask: plain (default; the reply exactly as before) | rain_yes_no | go_ok (a judgement first, from the data only)."""
    from trip_lifecycle import today_ist
    today = today_ist()
    the_day = resolve_day(day, today)
    if the_day is None or the_day < today:
        return ToolResult(lt("lookups.get_weather.1", lang, {"hi": "Kis din ka mausam?", "en": "For which day?", "bn": "কোন দিনের জন্য?"}), action="reply", error_code="bad_day")
    if (the_day - today).days >= 16:
        return ToolResult(lt("lookups.get_weather.2", lang, {"hi": "Itne aage ka mausam abhi pata nahi hai.", "en": "There's no forecast that far ahead yet.", "bn": "এত দিন পরের আবহাওয়ার পূর্বাভাস এখনো নেই।"}),
                          action="weather", error_code="too_far")
    target = None
    calls = None
    if place and place.strip():
        found = search(place.strip()[:120], search_fn)
        calls = found.google_calls
        if found.unavailable:
            return ToolResult(MAPS_UNAVAILABLE[lang], action="weather", error_code="maps_unavailable", google_calls=calls)
        hit = found.results[0] if found.results else None
        if hit:
            city, _ = city_state(hit)
            target = {"name": city or hit.get("name") or place.strip(), "latitude": hit["latitude"], "longitude": hit["longitude"]}
        else:
            return ToolResult(lt("lookups.get_weather.3", lang, {"hi": "Yeh jagah nahi mili.", "en": "I couldn't find that place.", "bn": "জায়গাটা খুঁজে পেলাম না।"}), action="weather",
                              error_code="not_found", google_calls=calls)
    else:
        target = _trip_destination(user_id, trip_id)
    if not target:
        return ToolResult(lt("lookups.get_weather.4", lang, {"hi": "Kis jagah ka mausam batau?", "en": "Weather for which place?", "bn": "কোন জায়গার আবহাওয়া?"}), action="reply", error_code="no_place")

    if forecast_fn is None:
        from weather_service import get_trip_forecast as forecast_fn
    try:
        fc = forecast_fn(float(target["latitude"]), float(target["longitude"]), the_day.isoformat(), the_day.isoformat())
        d = next((x for x in fc.get("days", []) if x.get("date") == the_day.isoformat()), None)
    except Exception:
        d = None
    if not d:
        return ToolResult(lt("lookups.get_weather.5", lang, {"hi": "Abhi mausam ki jaankari nahi mil rahi.", "en": "I couldn't get the weather right now.", "bn": "এখন আবহাওয়ার খবর পাওয়া যাচ্ছে না।"}),
                          action="weather", error_code="unavailable", google_calls=calls)
    when, name = _day_words(the_day, today, lang), target["name"]
    rain, hi_t = d.get("rainChancePercent"), d.get("tempMaxC")
    k = tkey(lang)
    parts = []
    if rain is not None:
        parts.append(RAIN_CHANCE[k].format(p=round(rain)))
    if hi_t is not None:
        parts.append(TEMP_HIGH[k].format(t=round(hi_t)))
    if not parts:
        return ToolResult(lt("lookups.get_weather.6", lang, {"hi": "Abhi mausam ki jaankari nahi mil rahi.", "en": "I couldn't get the weather right now.", "bn": "এখন আবহাওয়ার খবর পাওয়া যাচ্ছে না।"}),
                          action="weather", error_code="unavailable", google_calls=calls)
    reply = WEATHER_REPLY[k].format(when=when, name=name, parts=", ".join(parts))
    judged = weather_judgement(ask, rain, hi_t)
    if judged:
        reply = f"{WEATHER_JUDGEMENT[judged][k]} {reply}"
    return ToolResult(reply, action="weather", google_calls=calls)


# ---------------- the user's trips

@dataclass
class TripRow:
    id: str
    title: str
    destination: str
    start: Optional[date]
    end: Optional[date]
    status: str


def _destination_name(trip) -> str:
    try:
        d = json.loads(trip.destination_json or "{}")
    except (TypeError, ValueError):
        d = {}
    return (d.get("name") or d.get("city") or trip.title or "").strip()


def _to_date(raw: Any) -> Optional[date]:
    try:
        return date.fromisoformat(str(raw)[:10])
    except (TypeError, ValueError):
        return None


def load_user_trips(user_id: str, db=None) -> List[TripRow]:
    """The user's own trips (closed automatically if they ended, as on every trip read)."""
    from models_trip import TripModel
    from trip_lifecycle import close_finished_trips

    def _load(session):
        trips = session.query(TripModel).filter(TripModel.user_id == user_id).all()
        close_finished_trips(session, trips)
        return [TripRow(id=t.id, title=(t.title or "").strip(), destination=_destination_name(t),
                        start=_to_date(t.start_date), end=_to_date(t.end_date), status=(t.status or "PLANNING").upper())
                for t in trips]

    if db is not None:
        return _load(db)
    from database import get_db_context
    with get_db_context() as session:
        return _load(session)


def _today() -> date:
    from trip_lifecycle import today_ist
    return today_ist()


def _sort_open(trips: List[TripRow]) -> List[TripRow]:
    """Ongoing first, then upcoming by start date."""
    today = _today()
    return sorted(trips, key=lambda t: (0 if t.start and t.start <= today else 1, t.start or date.max))


def _when(t: TripRow, lang: str) -> str:
    if not t.start:
        return ""
    day = f"{t.start.day} {MONTHS_EN[t.start.month - 1][:3]}"
    return lt("lookups.when.1", lang, {"hi": f"{day} se", "en": f"from {day}", "bn": f"{day} থেকে"}, day=day)


def _days(t: TripRow, lang: str) -> str:
    """Item 2: the trip's length, start and end day both counted (10-14 Dec = 5 din). Empty if a date is missing."""
    if not t.start or not t.end or t.end < t.start:
        return ""
    n = (t.end - t.start).days + 1
    if n == 1 and tkey(lang) == "en":
        return "1 day"
    return lt("lookups.days.1", tkey(lang), {"hi": f"{n} din", "en": f"{n} days", "bn": f"{n} দিন"}, n=n)


def _spoken_trip(t: TripRow, lang: str) -> str:
    """'Kerala 10 Dec se, 5 din': the list's words for one trip (the reply and the memory both keep it)."""
    head = f"{_short_name(t)} {_when(t, lang)}".strip()
    days = _days(t, lang)
    return f"{head}, {days}" if days else head


def _short_name(t: TripRow) -> str:
    return (t.destination or t.title or "Trip").split(",")[0].strip()


def list_my_trips(user_id: str, lang: str, include_past: bool = False, db=None) -> ToolResult:
    trips = load_user_trips(user_id, db)
    pool = [t for t in trips if t.status in OPEN_STATUSES]
    if include_past:
        past = sorted([t for t in trips if t.status == "COMPLETED"], key=lambda t: t.start or date.min, reverse=True)
        pool = past
    else:
        pool = _sort_open(pool)
    nav = [{"type": "navigate", "to": "/trips"}]
    if not pool:
        reply = (lt("lookups.list_my_trips.1", lang, {"hi": "Aapki koi purani trip nahi hai.", "en": "You have no past trips.", "bn": "আপনার কোনো পুরোনো ট্রিপ নেই।"}) if include_past else
                 lt("lookups.list_my_trips.2", lang, {"hi": "Abhi aapki koi trip nahi hai. Nayi trip banani hai?", "en": "You don't have any trips yet. Want to plan one?", "bn": "আপনার এখনো কোনো ট্রিপ নেই। নতুন ট্রিপ বানাবেন?"}))
        return ToolResult(reply, ui_actions=nav, action="list_trips", error_code="no_trips")
    spoken = [_spoken_trip(t, lang) for t in pool[:MAX_SPOKEN_TRIPS]]
    joined = (", ".join(spoken[:-1]) + AND_WORD[tkey(lang)] + spoken[-1]) if len(spoken) > 1 else spoken[0]
    n = len(pool)
    if (hook := fn("lookups.list_trips_head_tail", lang)) is not None:
        head, tail = hook(n, include_past, n > MAX_SPOKEN_TRIPS)
    elif lang == "hi":
        head = f"Aapki {n} {'purani ' if include_past else ''}trip{'s' if n > 1 else ''} {'hain' if n > 1 else 'hai'}: "
        tail = ", aur bhi hain." if n > MAX_SPOKEN_TRIPS else "."
    elif lang == "bn":
        head = f"আপনার {n}টি {'পুরোনো ' if include_past else ''}ট্রিপ আছে: "
        tail = ", আরও আছে।" if n > MAX_SPOKEN_TRIPS else "।"
    else:
        head = f"You have {n} {'past ' if include_past else ''}trip{'s' if n > 1 else ''}: "
        tail = ", and more." if n > MAX_SPOKEN_TRIPS else "."
    return ToolResult(head + joined + tail, ui_actions=nav, action="list_trips")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).strip()


def _name_score(query: str, t: TripRow) -> float:
    q = _norm(query)
    if not q:
        return 0.0
    best = 0.0
    for cand in {_norm(t.destination), _norm(t.title), _norm(_short_name(t))}:
        if not cand:
            continue
        if q in cand or cand.split(" ")[0] == q.split(" ")[0]:
            return 1.0
        for word in cand.split():
            if len(word) >= 3 and sorted(word) == sorted(q):  # swapped letters from speech-to-text: "Gao" -> "Goa"
                return 0.9
            best = max(best, difflib.SequenceMatcher(None, q, word).ratio())
        best = max(best, difflib.SequenceMatcher(None, q, cand).ratio())
    return best


def parse_month(raw: Any) -> Optional[int]:
    if raw is None or raw == "":
        return None
    if isinstance(raw, int) and not isinstance(raw, bool):
        return raw if 1 <= raw <= 12 else None
    s = str(raw).strip().lower()
    if s.isdigit():
        n = int(s)
        return n if 1 <= n <= 12 else None
    return MONTH_ALIASES.get(s) or MONTH_ALIASES.get(s[:3])


def match_trips(user_id: str, name_or_destination: Optional[str] = None, month: Any = None,
                which: Optional[str] = None, db=None) -> Tuple[List[TripRow], List[TripRow]]:
    """(all of the user's trips, the ones matching name / month / next|current|last). Code only, user's own trips."""
    trips = load_user_trips(user_id, db)
    today = _today()
    which = (which or "").strip().lower() or None
    m = parse_month(month)
    query = (name_or_destination or "").strip()

    cands = list(trips)
    if query:
        scored = [(t, _name_score(query, t)) for t in cands]
        exact = [t for t, s in scored if s >= 1.0]
        # An exact name wins over look-alikes ("Udaipur" must not also pick a Jaipur trip, ratio 0.92).
        cands = exact or [t for t, s in scored if s >= 0.75]
    if m:
        cands = [t for t in cands if t.start and t.start.month == m]
    if which == "current":
        cands = [t for t in cands if t.start and t.end and t.start <= today <= t.end]
    elif which == "next":
        cands = [t for t in cands if t.start and t.start > today and t.status in OPEN_STATUSES]
        cands = sorted(cands, key=lambda t: t.start)[:1]
    elif which == "last":
        cands = [t for t in cands if t.status == "COMPLETED" or (t.end and t.end < today)]
        cands = sorted(cands, key=lambda t: t.start or date.min, reverse=True)[:1]
    elif len(cands) > 1:
        # By name only: prefer open trips; past ones only if nothing open matches.
        open_ones = [t for t in cands if t.status in OPEN_STATUSES]
        cands = open_ones or cands
    return trips, cands


NO_SUCH_TRIP = {"hi": "Is naam ki koi trip nahi mili.", "en": "I couldn't find a trip like that.", "bn": "এমন কোনো ট্রিপ পেলাম না।"}


WHICH_MONTH = {"hi": "{mo} wali", "en": "the {mo} one", "bn": "{mo}-এর টা"}


def which_trip_question(cands: List[TripRow], lang: str) -> str:
    """Several trips match: ask which, by month (or by date when the months are the same)."""
    cands = _sort_open(cands)[:3]
    months = [MONTHS_EN[t.start.month - 1] if t.start else "?" for t in cands]
    if len(set(months)) == len(months):
        options = [WHICH_MONTH[tkey(lang)].format(mo=mo) for mo in months]
    else:
        options = [_when(t, lang) for t in cands]
    name = _short_name(cands[0]) if len({_short_name(t) for t in cands}) == 1 else None
    sep = OR_WORD[tkey(lang)]
    if (hook := fn("lookups.which_trip_question", lang)) is not None:
        return hook(name, len(cands), sep.join(options))
    if lang == "hi":
        return (f"{name} ki {len(cands)} trips hain: " if name else f"{len(cands)} trips milin: ") + sep.join(options) + "?"
    if lang == "bn":
        return (f"{name}-এর {len(cands)}টি ট্রিপ আছে: " if name else f"{len(cands)}টি ট্রিপ পেলাম: ") + sep.join(options) + "?"
    return (f"You have {len(cands)} {name} trips: " if name else f"I found {len(cands)} trips: ") + sep.join(options) + "?"


def open_trip(user_id: str, lang: str, name_or_destination: Optional[str] = None, month: Any = None,
              which: Optional[str] = None, db=None) -> ToolResult:
    trips, cands = match_trips(user_id, name_or_destination, month, which, db)
    if not trips:
        return ToolResult(lt("lookups.open_trip.1", lang, {"hi": "Abhi aapki koi trip nahi hai.", "en": "You don't have any trips yet.", "bn": "আপনার এখনো কোনো ট্রিপ নেই।"}),
                          ui_actions=[{"type": "navigate", "to": "/trips"}], action="open_trip_none", error_code="no_trips")
    if not cands:
        return ToolResult(NO_SUCH_TRIP[lang], action="open_trip_none", error_code="not_found")
    if len(cands) == 1:
        t = cands[0]
        reply = lt("lookups.open_trip.2", lang, {"hi": f"{_short_name(t)} wali trip khol di.", "en": f"Opened your {_short_name(t)} trip.", "bn": f"আপনার {_short_name(t)} ট্রিপ খুলে দিলাম।"}, short_name=_short_name(t))
        return ToolResult(reply, ui_actions=[{"type": "open_trip", "trip_id": t.id}, {"type": "navigate", "to": "/trip"}],
                          action="open_trip")
    return ToolResult(which_trip_question(cands, lang), action="open_trip_ask", error_code="ambiguous")
