/**
 * The itinerary page's budget strip (pure; unit-tested in tests/budgetStrip.test.mjs).
 * Budget = trip.budget.targetAmount. Planned = the itinerary's known activity costs (estimatedCostInr, for the whole
 * group; unknown costs are not guessed) + travel (transportBudgetCost, the server's itinerary_service.plan_cost rule).
 * Spent = the trip's saved expenses (the same total the Expenses page shows).
 */

/** Same range as the server (trip_lifecycle MIN_BUDGET_INR / MAX_BUDGET_INR). */
export const MIN_BUDGET_INR = 1000;
export const MAX_BUDGET_INR = 10_000_000;

export interface BudgetStripModel {
  hasBudget: boolean;
  budget: number;
  /** null when no activity has a known cost */
  planned: number | null;
  spent: number;
  /** 0..100 of the budget */
  spentPct: number;
  plannedPct: number;
  overBudget: boolean;
  /** "Budget ₹25,000 · Planned ₹18,400 · Spent ₹3,200" (Planned left out when unknown) */
  label: string;
}

export const inr = (n: number): string => `₹${Math.round(n).toLocaleString('en-IN')}`;

const finite = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null);

/** Names route texts are matched against (itinerary_service.trip_places): the starting city, the destination, a work /
 * event trip's base area. 'Whitefield, Bengaluru' -> 'whitefield'. */
export interface TripPlaces { origin?: string; dest?: string; base?: string }

const placeKey = (name: unknown): string | undefined => {
  if (typeof name !== 'string') return undefined;
  const key = name.split(',')[0].trim().toLowerCase();
  return key.length >= 3 ? key : undefined;
};

export function tripPlaces(trip: { origin?: { name?: string } | null; destination?: { name?: string } | null;
                                   baseArea?: { name?: string } | null } | null | undefined): TripPlaces {
  return { origin: placeKey(trip?.origin?.name), dest: placeKey(trip?.destination?.name), base: placeKey(trip?.baseArea?.name) };
}

interface TransportLeg {
  status?: string | null; estimatedFare?: number | null;
  transportType?: string | null; pickupLocation?: string | null; dropoffLocation?: string | null;
}

/** A ride inside the destination (airport -> base area, a cab around town), not the journey there. Same rule as the
 * server's itinerary_service.leg_is_local. */
export function legIsLocal(t: TransportLeg, places: TripPlaces = {}, chosen = false): boolean {
  if (['FLIGHT', 'TRAIN'].includes(String(t.transportType || '').toUpperCase())) return false;
  const from = String(t.pickupLocation || '').toLowerCase();
  const to = String(t.dropoffLocation || '').toLowerCase();
  if (places.origin && from.includes(places.origin)) return false;
  if (places.base && to.includes(places.base)) return true;
  if (places.dest && from.includes(places.dest)) return true;
  return chosen;
}

/** What travel adds to the plan (same rule as the server's itinerary_service.transport_cost): everything the user
 * chose (anything not RECOMMENDED / CANCELLED) as stored. A chosen journey leg replaces the estimate; without one,
 * the cheapest recommended journey option there and back is added (a stored fare is one way, for the whole group).
 * A local ride the user adds never replaces the journey estimate. */
export function transportBudgetCost(transports: TransportLeg[] | null | undefined, places: TripPlaces = {}): number {
  const list = transports || [];
  const fare = (t: TransportLeg) => Math.max(0, finite(t.estimatedFare) ?? 0);
  const status = (t: TransportLeg) => String(t.status || '').toUpperCase();
  const chosen = list.filter((t) => !['RECOMMENDED', 'CANCELLED'].includes(status(t)));
  const total = chosen.reduce((sum, t) => sum + fare(t), 0);
  if (chosen.some((t) => !legIsLocal(t, places, true))) return total;
  const recommended = list.filter((t) => status(t) === 'RECOMMENDED');
  const journey = recommended.filter((t) => !legIsLocal(t, places));
  const legs = journey.length ? journey : recommended;
  return total + (legs.length ? Math.min(...legs.map(fare)) * 2 : 0);
}

/** Sum of the known activity costs, or null if none is known. */
export function plannedCost(itinerary: { days?: { activities?: { estimatedCostInr?: number | null }[] }[] } | null | undefined): number | null {
  let total = 0;
  let known = false;
  for (const d of itinerary?.days || []) {
    for (const a of d.activities || []) {
      const c = finite(a.estimatedCostInr);
      if (c !== null && c >= 0) { total += c; known = true; }
    }
  }
  return known ? total : null;
}

export function spentTotal(expenses: { amount?: number | null }[] | null | undefined): number {
  return (expenses || []).reduce((sum, e) => sum + (finite(e.amount) ?? 0), 0);
}

const pct = (part: number, whole: number) => (whole > 0 ? Math.min(100, Math.max(0, Math.round((part / whole) * 100))) : 0);

/** The plan's cost against the budget: activities + travel (null when neither is known). */
export function planTotal(activities: number | null, travel: number): number | null {
  if (activities === null && !(travel > 0)) return null;
  return (activities ?? 0) + Math.max(0, travel);
}

export function budgetStripModel(targetAmount: unknown, planned: number | null, spent: number, travel = 0): BudgetStripModel {
  const budget = finite(targetAmount) ?? 0;
  const hasBudget = budget > 0;
  const parts = [hasBudget ? `Budget ${inr(budget)}` : 'No budget set'];
  if (planned !== null) parts.push(travel > 0 ? `Planned ${inr(planned)} (incl. travel ${inr(travel)})` : `Planned ${inr(planned)}`);
  parts.push(`Spent ${inr(spent)}`);
  return {
    hasBudget,
    budget,
    planned,
    spent,
    spentPct: pct(spent, budget),
    plannedPct: pct(planned ?? 0, budget),
    overBudget: hasBudget && Math.max(spent, planned ?? 0) > budget,
    label: parts.join(' · '),
  };
}

/** The "Set budget" field: "25,000" / "25000" -> 25000; null with a reason when it can't be saved. */
export function parseBudgetInput(raw: string): { amount: number | null; error: string | null } {
  const cleaned = (raw || '').replace(/[₹,\s]/g, '');
  if (!cleaned) return { amount: null, error: 'Enter the budget in rupees.' };
  const n = Number(cleaned);
  if (!Number.isFinite(n)) return { amount: null, error: 'Enter the budget in rupees.' };
  if (n < MIN_BUDGET_INR || n > MAX_BUDGET_INR) {
    return { amount: null, error: `Budget must be between ${inr(MIN_BUDGET_INR)} and ${inr(MAX_BUDGET_INR)}.` };
  }
  return { amount: Math.round(n), error: null };
}

/** The itinerary strip's note about the trimming done when the plan was made (trip.budget.autoFit), or null. */
export function autoFitNote(autoFit: { removed?: number; saved?: number; fits?: boolean; over?: number; travel?: number } | null | undefined,
                            budget: number): string | null {
  if (!autoFit) return null;
  if (autoFit.fits === false) {
    const travel = autoFit.travel || 0;
    // Name travel only when it's the cause; otherwise the stays / events kept or one stop per day are.
    return travel > budget
      ? `Still ${inr(autoFit.over || 0)} over: travel there and back alone costs ${inr(travel)}. Raise the budget or pick cheaper travel.`
      : `Still ${inr(autoFit.over || 0)} over after trimming. Raise the budget or remove more stops.`;
  }
  const n = autoFit.removed || 0;
  if (n > 0) return `Trimmed ${n} paid stop${n === 1 ? '' : 's'} (${inr(autoFit.saved || 0)}) to fit your ${inr(budget)} budget.`;
  return null;
}

/** Sum of the DINING activities' known costs (meals already in the plan; the meals reserve doesn't count them twice). */
export function diningPlanned(itinerary: { days?: { activities?: { estimatedCostInr?: number | null; activityType?: string | null }[] }[] } | null | undefined): number {
  let total = 0;
  for (const d of itinerary?.days || []) {
    for (const a of d.activities || []) {
      const c = finite(a.estimatedCostInr);
      if (c !== null && c > 0 && String(a.activityType || '').toUpperCase() === 'DINING') total += c;
    }
  }
  return total;
}

/** What an upgrade keeps for stays and everyday meals (trip.budget.reserve from the server; same rule as
 * budget_guard.combine_reserve, which Budget AI's UPGRADE uses): stays + the meals not already planned as DINING. */
export function rampReserve(reserve: { stays?: number; meals?: number } | null | undefined, dining = 0): number {
  if (!reserve) return 0;
  return Math.max(0, finite(reserve.stays) ?? 0) + Math.max(0, (finite(reserve.meals) ?? 0) - Math.max(0, dining));
}

/** Money free for upgrades: the budget less the stay / meals reserve and the plan (activities + travel). */
export function spareForRamp(budget: number, reserve: number, planned: number | null): number {
  if (!(budget > 0)) return 0;
  return Math.max(0, budget - Math.max(0, reserve) - (planned ?? 0));
}
