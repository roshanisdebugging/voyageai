/**
 * Identity of a place card, so "Saved" and "Added to Day N" stick to one place (unit-tested in tests/placeKey.test.mjs).
 * AI cards are numbered "act_1", "rec_id_1"… again for every destination and answer, so their ID alone means nothing.
 */

/** FNV-1a, base 36: short and safe inside an ID or a URL. */
function hash(text: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return (h >>> 0).toString(36);
}

const norm = (s?: string | null): string => (s || '').trim().toLowerCase().replace(/\s+/g, ' ');

/** Destination + place ID (+ name: the AI can give the same number to another place the next day). */
export function placeKey(destination: string | null | undefined, id: string, title: string): string {
  const where = norm((destination || '').split(',')[0]);
  return `hl-${hash(`${where}|${id}|${norm(title)}`)}-${id.replace(/[^A-Za-z0-9_-]/g, '_')}`;
}

/** The ID sent with "add to itinerary". The server uses it as the stop's own ID, so it must differ per trip. */
export const stopIdFor = (placeId: string, tripId: string): string => `${placeId}--${hash(tripId)}`;

export interface PlaceRef {
  place_id: string;
  title: string;
  /** The plain ID this card was saved or added under before keys existed. It only counts with the same name. */
  legacyId?: string;
}

/** The saved record that is this very place, or undefined. */
export function savedRecord<T extends { place_id: string; title: string }>(saved: readonly T[], ref: PlaceRef): T | undefined {
  return saved.find((p) => p.place_id === ref.place_id)
    ?? saved.find((p) => !!ref.legacyId && p.place_id === ref.legacyId && p.title === ref.title);
}
