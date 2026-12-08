/**
 * "Use current location: {city}" under the starting-city field: only for a reading from the last 10 minutes, accurate
 * to 1 km, in India (the same limits as the voice offer, backend voice/ws.py). Nothing is filled in by itself.
 * Pure; unit-tested in tests/currentOrigin.test.mjs.
 */
export const ORIGIN_LOCATION_MAX_AGE_MS = 10 * 60 * 1000;
const MAX_ACCURACY_M = 1000;

type Reading = { lat: number; lng: number; accuracy_m: number; updatedAt: number };

export function isFreshForOrigin(r: Reading | null | undefined, now: number): r is Reading {
  return Boolean(r)
    && Number.isFinite(r!.accuracy_m) && r!.accuracy_m >= 0 && r!.accuracy_m <= MAX_ACCURACY_M
    && r!.lat >= 6.0 && r!.lat <= 37.5 && r!.lng >= 68.0 && r!.lng <= 97.5
    && now - r!.updatedAt <= ORIGIN_LOCATION_MAX_AGE_MS;
}

/** The chip's text, or null when there is no chip: a starting city already chosen, no fresh location, or no city. */
export function currentLocationChip(value: unknown, r: Reading | null | undefined, city: { name?: string } | null,
  now: number): string | null {
  if (value || !isFreshForOrigin(r, now) || !city?.name) return null;
  return `Use current location: ${city.name}`;
}
