"""Test-only: a fake Google place pool for Agra (Places Text Search results with opening hours), an in-memory cache,
and helpers. Import after tests.fake_billing_setup (or any setup that puts backend/ on sys.path)."""
from datetime import timedelta

import open_places as OP
from trip_lifecycle import today_ist

AGRA = {"name": "Agra", "country": "India", "region": "Uttar Pradesh", "latitude": 27.1767, "longitude": 78.0081}


class MemStore:
    def __init__(self):
        self.d = {}

    def get(self, key):
        return self.d.get(key)

    def set(self, key, value, ttl=OP.CACHE_TTL_S):
        self.d[key] = value


def per(oday, oh, om, cday, ch, cm):
    return {"open": {"day": oday, "hour": oh, "minute": om}, "close": {"day": cday, "hour": ch, "minute": cm}}


DAILY_9_5 = [per(d, 9, 0, d, 17, 0) for d in range(7)]
TAJ_HOURS = [per(d, 6, 0, d, 18, 30) for d in range(7) if d != 5]          # closed on Fridays (Google day 5)
DINNER_HOURS = [per(d, 12, 0, d, 23, 0) for d in range(7)]


def res(pid, name, lat, lng, periods, rating, types=("tourist_attraction",)):
    return {"place_id": pid, "name": name, "latitude": lat, "longitude": lng, "periods": periods, "rating": rating,
            "types": list(types), "business_status": "OPERATIONAL"}


SIGHTS = [res("pid_taj_000000", "Taj Mahal", 27.1751, 78.0421, TAJ_HOURS, 4.8),
          res("pid_fort_00000", "Agra Fort", 27.1795, 78.0211, DAILY_9_5, 4.6),
          res("pid_itimad_000", "Itimad-ud-Daulah", 27.1929, 78.0313, DAILY_9_5, 4.5),
          res("pid_mehtab_000", "Mehtab Bagh", 27.1797, 78.0440, DAILY_9_5, 4.4),
          res("pid_akbar_0000", "Akbar's Tomb", 27.2208, 77.9505, DAILY_9_5, 4.5),
          res("pid_ghat_00000", "Unlisted Ghat", 27.18, 78.03, None, 4.0)]            # no hours: never in the pool
FOOD = [res("pid_pinch_0000", "Pinch of Spice", 27.1601, 78.0140, DINNER_HOURS, 4.3, ("restaurant",)),
        res("pid_peshawri_0", "Peshawri", 27.1620, 78.0400, DINNER_HOURS, 4.6, ("restaurant",))]


class FakeSearch:
    """Stands in for open_places._default_search (one Places Text Search call each)."""

    def __init__(self):
        self.calls, self.down, self.empty = [], False, False

    def __call__(self, query, bias):
        self.calls.append(query)
        if self.down:
            from services.google_maps_service import GoogleUnreachable
            raise GoogleUnreachable("network")
        if self.empty:
            return []
        if "restaurant" in query:
            return FOOD
        if "attractions" in query:
            return SIGHTS
        return []


def install():
    """Turns the hours steps on with a fake Google and an empty in-memory cache. Returns the FakeSearch."""
    search = FakeSearch()
    OP.enabled = lambda: True
    OP.STORE = MemStore()
    OP._default_search = search
    return search


def ref(pid):
    return OP.ref_of(pid)


def thursday_start():
    """The first Thursday at least 5 days ahead: a 3-day trip is Thu, Fri (Taj closed), Sat."""
    d = today_ist() + timedelta(days=5)
    while d.weekday() != 3:
        d += timedelta(days=1)
    return d
