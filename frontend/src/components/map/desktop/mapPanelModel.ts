/** Pure rules for the desktop map panel (unit-tested in tests/mapPanelModel.test.mjs). */
import { formatStraightLine, haversineMeters } from '../mapLogic';

/** Where the listed places were searched around: the device, the open trip's destination, or a panned-to area. */
export type MapScope = 'near' | 'trip' | 'area';

export const nearestFirst = <T extends { distanceMeters?: number }>(places: T[]): T[] =>
  [...places].sort((a, b) => (a.distanceMeters ?? Infinity) - (b.distanceMeters ?? Infinity));

/** Keep dining matches in server order within the distance-sorted list's food slots. */
export function mapDisplayOrder<T extends { distanceMeters?: number; canonicalCategory?: string }>(places: T[]): T[] {
  const food = places.filter(p => p.canonicalCategory === 'food');
  let next = 0;
  return nearestFirst(places).map(p => p.canonicalCategory === 'food' ? food[next++] : p);
}

/** The line over the list. Distances are always measured from the place named here. */
export function listCaption(scope: MapScope, destination: string): string {
  if (scope === 'trip') return `Around ${destination || 'your trip'} · distances from the centre`;
  if (scope === 'area') return 'This area · distances from its centre';
  return 'Near you · nearest first';
}

export const rowDistance = (meters: number | undefined): string | null =>
  meters === undefined || !Number.isFinite(meters) ? null : formatStraightLine(meters);

const NOUNS: Record<string, string> = { sights: 'sights', food: 'food places', hotels: 'stays', experiences: 'experiences' };

/** "No stays found near you" / "No places found around Goa". */
export function emptyText(category: string, scope: MapScope, destination: string): string {
  const where = scope === 'trip' ? `around ${destination || 'your trip'}` : scope === 'area' ? 'in this area' : 'near you';
  return `No ${NOUNS[category] ?? 'places'} found ${where}`;
}

/** The one banner over the list when places in it can't go into the open trip. Null when they all can. */
export function outsideBanner(outside: number, total: number, destination: string): string | null {
  if (!outside || !destination) return null;
  return outside === total
    ? `Outside your ${destination} trip area`
    : `${outside} of ${total} places are outside your ${destination} trip area`;
}

export interface Bounds { north: number; south: number; east: number; west: number }

/** The search that covers what is on screen: its centre, and the distance to a corner (the server's limits). */
export function areaOf(b: Bounds): { lat: number; lng: number; radius: number } {
  const lat = (b.north + b.south) / 2;
  const lng = (b.east + b.west) / 2;
  return { lat, lng, radius: Math.round(Math.min(50000, Math.max(500, haversineMeters(lat, lng, b.north, b.east)))) };
}

/** Panned or zoomed far enough from the searched area that searching again would show something else. */
export function movedAway(searched: { lat: number; lng: number; radius: number }, view: { lat: number; lng: number; radius: number }): boolean {
  const shift = haversineMeters(searched.lat, searched.lng, view.lat, view.lng);
  return shift > Math.max(400, Math.min(searched.radius, view.radius) * 0.4) || view.radius > searched.radius * 2;
}

/** Google Maps directions in a new tab: no API call. */
export const directionsUrl = (lat: number, lng: number): string =>
  `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`;

/** Google place IDs only (the backend's rule); our own "poi-…" and "voice-…" IDs have no Google details. */
export const hasGoogleDetails = (id: string): boolean => /^[A-Za-z0-9_-]{10,300}$/.test(id) && !/^(poi|voice|focus|hl)-/.test(id);
