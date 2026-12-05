/** Cost labels (unit-tested in tests/price.test.mjs). "Free" is said only when the cost is known to be 0. */

export const PRICE_UNLISTED = 'Price not listed';

/** A real amount (0 included), also when it arrives as digits in a string; null when unknown. */
export function knownAmount(value: unknown): number | null {
  const n = typeof value === 'string' && /^\s*\d+(\.\d+)?\s*$/.test(value) ? Number(value) : value;
  return typeof n === 'number' && Number.isFinite(n) && n >= 0 ? n : null;
}

/** "₹1,500", "Free" or "Price not listed". */
export function priceText(value: unknown, free = 'Free'): string {
  const n = knownAmount(value);
  if (n === null) return PRICE_UNLISTED;
  return n === 0 ? free : `₹${n.toLocaleString('en-IN')}`;
}

/** The server's description for a stop the traveller added from a place card. */
const ADDED_STOP = 'Curated spot: ';

/**
 * A stop's cost in the itinerary. The server stores 0 for a place added without a price, so on those stops 0 means
 * unknown, not free.
 */
export function stopCostText(stop: { estimatedCostInr?: number | null; description?: string | null }, free = 'Free'): string {
  if (stop.estimatedCostInr === 0 && stop.description?.startsWith(ADDED_STOP)) return PRICE_UNLISTED;
  return priceText(stop.estimatedCostInr, free);
}
