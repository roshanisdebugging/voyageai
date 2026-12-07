"""
budget_guard: is a budget realistic for the trip (days, people, distance)? Pure, no database.
Run from backend/: python -m tests.test_budget_guard
"""
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

import budget_guard as g  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""), flush=True)


DELHI, JAIPUR, CHENNAI = (28.61, 77.21), (26.91, 75.79), (13.08, 80.27)
RANGE = dict(min_inr=1000, max_inr=10_000_000)


def assess(amount, days=4, adults=3, children=0, origin=None, dest=JAIPUR):
    return g.assess_budget(amount, days, adults, children, origin, dest, **RANGE)


r = assess(10, origin=DELHI)
check("₹10 for 3 people x 4 days: TOO_LOW, blocked, says what it needs",
      r["verdict"] == "TOO_LOW" and not r["ok"] and g.inr(r["floor"]) in r["message"] and "₹10 can't cover" in r["message"],
      r["message"])
check("TOO_LOW suggests an amount the user can take (never below a comfortable plan)",
      r["suggestedAmount"] and r["comfortableMin"] <= r["suggestedAmount"] <= r["ceiling"], r["suggestedAmount"])

r = assess(30)
check("'30' for a ₹30,000 trip: did you mean ₹30,000?", r["verdict"] == "TOO_LOW" and r["suggestedAmount"] == 30000
      and "Did you mean ₹30,000?" in r["message"], r["message"])

r = assess(1_000_000_000, origin=DELHI)
check("₹100 crore: TOO_HIGH, blocked, gives the realistic range", r["verdict"] == "TOO_HIGH" and not r["ok"]
      and g.inr(r["ceiling"]) in r["message"] and g.inr(r["floor"]) in r["message"], r["message"])

r = assess(40_000_000)   # 4 crore where 40,000 was meant (three extra zeros)
check("extra zeros are caught as a typo", r["verdict"] == "TOO_HIGH" and r["suggestedAmount"] == 40000, r)

b = g.trip_bounds(4, 3, 0, None, JAIPUR)
r = assess(b["floor"] + 100)
check("just above the floor: TIGHT, allowed with a note", r["verdict"] == "TIGHT" and r["ok"] and r["message"], r)
r = assess(b["comfortableMin"] + 5000)
check("a normal amount: OK, no message", r["verdict"] == "OK" and r["ok"] and r["message"] == "", r)
r = assess(b["ceiling"] + 1000)
check("above the ceiling but not absurd: HIGH, allowed with a note", r["verdict"] == "HIGH" and r["ok"] and r["message"], r)

no_origin = g.trip_bounds(4, 3, 0, None, JAIPUR)
near = g.trip_bounds(4, 3, 0, DELHI, JAIPUR)
far = g.trip_bounds(4, 3, 0, CHENNAI, JAIPUR)
check("no starting city: no travel reserve", no_origin["travelReserve"] == 0)
check("distance raises the floor (Chennai > Delhi > none)",
      far["floor"] > near["floor"] > no_origin["floor"] and far["travelReserve"] > near["travelReserve"] > 0,
      (no_origin["floor"], near["floor"], far["floor"]))
check("a child counts as half for daily costs, a full seat for fares",
      g.trip_bounds(4, 2, 2, None, JAIPUR)["floor"] == g.trip_bounds(4, 3, 0, None, JAIPUR)["floor"]
      and g.cheapest_round_trip(DELHI, JAIPUR, 4) > g.cheapest_round_trip(DELHI, JAIPUR, 3))
check("longer trips need more", g.trip_bounds(10, 2, 0)["floor"] > g.trip_bounds(2, 2, 0)["floor"])

check("the fixed range still applies: below ₹1,000 is always TOO_LOW",
      g.assess_budget(999, 1, 1, 0, **RANGE)["verdict"] == "TOO_LOW")
check("the fixed range still applies: above ₹1 crore is always TOO_HIGH, even for a huge group",
      g.assess_budget(10_000_001, 30, 20, 0, **RANGE)["verdict"] == "TOO_HIGH")
check("not a number: TOO_LOW with a clear ask", g.assess_budget("abc", 2, 2, **RANGE)["verdict"] == "TOO_LOW"
      and "Enter the budget" in g.assess_budget("abc", 2, 2, **RANGE)["message"])
check("bad coordinates are ignored, not an error", g.trip_bounds(2, 2, 0, {"latitude": "x"}, (0, 0))["travelReserve"] == 0)
check("Indian digit grouping", g.inr(12345678) == "₹1,23,45,678" and g.inr(999) == "₹999" and g.inr(100000) == "₹1,00,000")
check("nice rounding", g.nice_up(13080) == 13100 and g.nice_up(452300) == 453000 and g.nice_down(1836000) == 1830000)

# ---------------- ramp-up reserve: stays + everyday meals by tier
parts = [g.stay_meal_parts(a, 3, 2, 0) for a in (12000, 30000, 60000, 90000)]
check("reserve per tier (2 adults, 3 days): BUDGET / MODERATE / PREMIUM / LUXURY",
      parts == [(3000, 2400), (7000, 5400), (16000, 12000), (40000, 24000)], parts)
check("rooms = ceil(adults / 2), children share", g.stay_meal_parts(30000, 2, 3, 2)[0] == 2 * 3500
      and g.stay_meal_parts(8000, 2, 1, 0)[0] == 3500)
check("a 1-day trip has no stay", g.stay_meal_parts(30000, 1, 2, 0)[0] == 0)
check("DINING already in the plan lowers the meals part (never below 0)",
      g.stay_meal_reserve(30000, 3, 2, 0, 2000) == 7000 + 3400 and g.stay_meal_reserve(30000, 3, 2, 0, 99999) == 7000)
check("spend target never goes negative", g.spend_target(10000, 2000, 3000) == 5000 and g.spend_target(5000, 2000, 9000) == 0)
check("no budget -> no reserve", g.stay_meal_parts(0, 3, 2) == (0, 0))

print(f"\n{sum(results)}/{len(results)} passed", flush=True)
sys.exit(0 if all(results) else 1)
