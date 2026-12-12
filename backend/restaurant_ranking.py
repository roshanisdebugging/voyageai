"""Rank dining candidates after the shared provider cache, before display limits."""
import logging
import math
import re

VEG = "VEGETARIAN"
NON_VEG = "NON_VEGETARIAN"
MIXED = "MIXED"
FOOD_TYPES = {"restaurant", "cafe", "food", "bakery", "coffee_shop", "tea_house",
              "meal_takeaway", "meal_delivery", "fast_food_restaurant"}
_MEAT = re.compile(r"\b(?:non[ -]?veg(?:etarian)?|chicken|mutton|fish|seafood|pork|beef|steak|murgh|मांसाहारी|चिकन|ননভেজ|চিকেন)\b")
_VEG = re.compile(r"\b(?:veg(?:etarian)?|vegan|jain|shakahari|शाकाहारी|वेज|নিরামিষ)\b")
_PURE = re.compile(r"\b(?:(?:pure|only|100%|strictly)\s*veg(?:etarian)?|veg(?:etarian)? only)\b")


def explicit_diet(query):
    text = query.lower() if isinstance(query, str) else ""
    if re.search(r"\b(?:mixed|both veg|veg (?:and|aur|&) non[ -]?veg)\b", text):
        return MIXED
    if re.search(r"\b(?:no|avoid|without) (?:meat|non[ -]?veg)\b|non[ -]?veg (?:nahi|nhi)", text):
        return VEG
    if any(word in text for word in ("मांसाहारी", "नॉन वेज", "नॉनवेज", "चिकन", "ননভেজ", "চিকেন", "আমিষ")):
        return NON_VEG
    if any(word in text for word in ("शाकाहारी", "वेज", "নিরামিষ")):
        return VEG
    if re.search(r"\b(?:vegan|vegetarian|veg|plant.based|mock) (?:chicken|meat|fish)\b", text):
        return VEG
    if _MEAT.search(text):
        return NON_VEG
    if _VEG.search(text):
        return VEG
    return None


def saved_diet(values):
    if not values:
        return None
    veg = any(v in values for v in (VEG, "VEGAN", "JAIN"))
    meat = NON_VEG in values
    if MIXED in values or veg == meat:
        return MIXED
    return VEG if veg else NON_VEG


def resolve_diet(user_id, trip_id=None, query="", db=None):
    override = explicit_diet(query)
    if override:
        return override
    if not user_id or str(user_id).startswith("guest_"):
        return MIXED
    if db is None:
        from database import get_db_context
        from sqlalchemy.exc import SQLAlchemyError
        try:
            with get_db_context() as session:
                return resolve_diet(user_id, trip_id, db=session)
        except SQLAlchemyError:
            logging.getLogger(__name__).warning("Dining preferences unavailable for nearby lookup")
            return MIXED
    from ownership import find_owned_trip
    from models_db import UserPreferencesModel
    trip = find_owned_trip(db, trip_id, user_id)
    if trip:
        preference = saved_diet((trip.preferences_snapshot or {}).get("dietaryPreferences"))
        if preference:
            return preference
    profile = db.query(UserPreferencesModel).filter_by(user_id=user_id).first()
    return (saved_diet(profile.dietary_preferences) if profile else None) or MIXED


def is_food(place):
    category = str(place.get("category") or "").lower().replace(" ", "_")
    types = set(place.get("types") or []) | {category, place.get("primary_type")}
    return bool(types & FOOD_TYPES) or any(t and t.endswith("_restaurant") for t in types)


def match_level(place, diet):
    """2 = strong indication, 1 = serves requested food, 0 = unknown, -1 = contrary evidence."""
    if diet == MIXED:
        return 0
    name = (place.get("name") or place.get("title") or "").lower()
    types = set(place.get("types") or [])
    pure = bool(_PURE.search(name) or types & {"vegetarian_restaurant", "vegan_restaurant"})
    meat = bool(_MEAT.search(name) or types & {"steak_house", "seafood_restaurant", "chicken_restaurant"})
    summary = str(place.get("description") or "").lower()
    if re.search(r"\b(?:serves|serving|specializes in|known for) (?:chicken|mutton|seafood|fish|steaks?)\b", summary):
        meat = True
    if diet == NON_VEG:
        if pure:
            return -1
        return 2 if meat else 0
    if place.get("servesVegetarianFood") is False:
        return -1
    if pure and not meat:
        return 2
    if place.get("servesVegetarianFood") is True or (_VEG.search(name) and not meat):
        return 1
    return 0


def quality(place):
    raw_rating = place.get("rating")
    rating = min(5, max(0, raw_rating)) if isinstance(raw_rating, (float, int)) else 0
    count = place.get("userRatingCount") or place.get("rating_count") or place.get("user_rating_count") or 0
    meters = place.get("distance_m", place.get("distanceMeters"))
    proximity = 1 / (1 + max(0, meters) / 1000) if meters is not None else 0
    reviews = min(1, math.log1p(max(0, count)) / math.log1p(1000)) if isinstance(count, int) else 0
    availability = {True: 1, False: 0, None: 0.5}[place.get("open_now")]
    return 45 * rating / 5 + 30 * proximity + 15 * reviews + 10 * availability


def rank_food(places, diet):
    """Stable ordering. Never modify cached rows or infer that missing data means non-veg."""
    def key(place):
        return match_level(place, diet), quality(place)

    ranked = sorted(places, key=key, reverse=True)
    if diet == MIXED:
        return ranked
    # Mark fallbacks without making claims about menus from names alone.
    return [dict(place, checkMenu=True) if match_level(place, diet) <= 0 else place for place in ranked]


def rank_food_slots(places, diet):
    """Preserve every non-food position on a mixed map or Explore list."""
    food = iter(rank_food([p for p in places if is_food(p)], diet))
    return [next(food) if is_food(p) else p for p in places]
