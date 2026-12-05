/** Pure rules for the Explore page (unit-tested in tests/exploreModel.test.mjs). */
import type { ActivityItem, EventItem } from '../../types';
import type { Trip } from '../../features/trip/types';
import { tripCoverFrom, type ImageCreditInfo } from '../../utils/imageSources';
import { formatDateRange } from '../home/tripDates';

export const CATEGORIES = ['All', 'Food', 'Sights', 'Events', 'Nightlife', 'Culture', 'Adventure'] as const;

/** Places under a category: its name appears in the place's category or tag. Events have their own tab. */
export function placesIn(places: ActivityItem[], category: string): ActivityItem[] {
  if (category === 'All') return places;
  if (category === 'Events') return [];
  const wanted = category.toLowerCase();
  return places.filter((p) => (p.category || '').toLowerCase().includes(wanted) || (p.tag || '').toLowerCase().includes(wanted));
}

export const eventsIn = (events: EventItem[], category: string): EventItem[] =>
  category === 'All' || category === 'Events' ? events : [];

export const countIn = (places: ActivityItem[], events: EventItem[], category: string): number =>
  placesIn(places, category).length + eventsIn(events, category).length;

const NOUNS: Record<string, string> = {
  All: 'places', Food: 'food places', Sights: 'sights', Events: 'events',
  Nightlife: 'nightlife', Culture: 'culture spots', Adventure: 'adventure activities',
};

/** "No nightlife found near Lohana South". */
export const emptyTitle = (category: string, place: string, nearMe: boolean): string =>
  `No ${NOUNS[category] ?? category.toLowerCase()} found${place ? ` ${nearMe ? 'near' : 'in'} ${place}` : ''}`;

const rupees = (n: number): string => `₹${n.toLocaleString('en-IN')}`;
const known = (n: unknown): n is number => typeof n === 'number' && Number.isFinite(n) && n >= 0;

/** "Free entry" only when the cost is known to be 0; unknown costs say nothing. */
export const placePrice = (cost: unknown): string | null => (!known(cost) ? null : cost === 0 ? 'Free entry' : `Est. ${rupees(cost)}`);
export const eventPrice = (price: unknown): string | null => (!known(price) ? null : price === 0 ? 'Free entry' : `${rupees(price)} per ticket`);

/** "9 Dec"; text that is not a date stays as it came. */
export const eventDate = (date?: string): string | null => (date ? formatDateRange(date, date) || date : null);

const firstPart = (name?: string): string => (name || '').split(',')[0].trim().toLowerCase();

export type SpotlightPhoto = ImageCreditInfo & { url: string; caption: string | null };

/**
 * A picture for the spotlight, only from ones that already exist: the trip's cover when the spotlight is about the
 * trip's destination, else one of the places' pictures (named, taken from the end so it isn't the first card's).
 */
export function spotlightPhoto(destination: string, trip: Trip | null | undefined, places: ActivityItem[]): SpotlightPhoto | null {
  if (trip && firstPart(destination) && firstPart(trip.destination?.name) === firstPart(destination)) {
    const cover = tripCoverFrom(trip);
    if (cover.url) return { ...cover, url: cover.url, caption: null };
  }
  const shown = [...places].reverse().find((p) => p.photos?.[0]);
  return shown ? { url: shown.photos[0], source: shown.photoSource, credit: shown.photoCredit, creditUrl: shown.photoCreditUrl, caption: `Pictured: ${shown.title}` } : null;
}
