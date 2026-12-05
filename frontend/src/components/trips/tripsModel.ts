/** Pure rules for the My Trips page (unit-tested in tests/tripsModel.test.mjs). */
import { isPastTrip, todayInIndia, tripRepository } from '../../features/trip/tripRepository';
import type { Trip } from '../../features/trip/types';
import { parseISODate, tripStatus } from '../home/tripDates';

export type TripTab = 'ACTIVE' | 'UPCOMING' | 'PAST' | 'ARCHIVED';

export const TRIP_TABS: { id: TripTab; label: string }[] = [
  { id: 'ACTIVE', label: 'Active / Planning' },
  { id: 'UPCOMING', label: 'Upcoming' },
  { id: 'PAST', label: 'Past' },
  { id: 'ARCHIVED', label: 'Archived' },
];

const statusOf = (trip: Trip): string => (trip.status || '').toUpperCase();

/** The trips under a tab. Past trips come newest first; the others keep the list's order. */
export function tripsForTab(trips: Trip[], tab: TripTab, today: string = todayInIndia()): Trip[] {
  const list = trips.filter((trip) => {
    const status = statusOf(trip);
    const past = isPastTrip(trip, today);
    if (tab === 'ACTIVE') return !past && (status === 'ACTIVE' || status === 'PLANNING');
    if (tab === 'UPCOMING') return !past && (status === 'UPCOMING' || status === 'CONFIRMED');
    if (tab === 'PAST') return past;
    return status === 'ARCHIVED' || status === 'CANCELLED';
  });
  if (tab === 'PAST') list.sort((a, b) => (b.endDate || '').localeCompare(a.endDate || ''));
  return list;
}

/** Desktop order: current and upcoming trips soonest first, so the featured one leads. */
export function orderedForTab(trips: Trip[], tab: TripTab, today: string = todayInIndia()): Trip[] {
  const list = tripsForTab(trips, tab, today);
  if (tab === 'ACTIVE' || tab === 'UPCOMING') list.sort((a, b) => (a.startDate || '').localeCompare(b.startDate || ''));
  return list;
}

/** The large card: the trip under way, else the next one. Past and archived trips have none. */
export const featuredTripId = (list: Trip[], tab: TripTab): string | null =>
  tab === 'ACTIVE' || tab === 'UPCOMING' ? tripRepository.selectCurrentTripId(list) : null;

export type TripPhase = 'travelling' | 'ahead' | 'past' | 'shelved';

export function tripPhase(trip: Trip, today: string = todayInIndia()): TripPhase {
  const status = statusOf(trip);
  if (status === 'ARCHIVED' || status === 'CANCELLED') return 'shelved';
  if (isPastTrip(trip, today)) return 'past';
  return (trip.startDate || '').slice(0, 10) <= today && !!trip.startDate ? 'travelling' : 'ahead';
}

const STATUS_LABELS: Record<string, string> = {
  PLANNING: 'Planning', UPCOMING: 'Upcoming', CONFIRMED: 'Confirmed', ACTIVE: 'Active',
  ARCHIVED: 'Archived', CANCELLED: 'Cancelled', COMPLETED: 'Completed',
};

/** The chip on a card. Dates win over the saved status once a trip is under way or over. */
export function statusChip(trip: Trip, today: string = todayInIndia()): string {
  const phase = tripPhase(trip, today);
  if (phase === 'travelling') return 'Travelling';
  if (phase === 'past') return 'Completed';
  return STATUS_LABELS[statusOf(trip)] ?? 'Planning';
}

/** "In 5 days", "Tomorrow", "Day 2 of 4". Null for a finished or shelved trip (the chip already says it). */
export function countdown(trip: Trip, today: string = todayInIndia()): string | null {
  const phase = tripPhase(trip, today);
  if (phase === 'past' || phase === 'shelved') return null;
  return tripStatus(trip.startDate, trip.endDate, parseISODate(today) ?? new Date());
}

/** The trip title, only when it says more than the destination (the server's default is "<place> Tour Package"). */
export function distinctTitle(trip: Trip): string | null {
  const title = (trip.title || '').trim();
  const place = (trip.destination?.name || '').trim();
  if (!title || !place) return null;
  const lower = title.toLowerCase();
  return lower === place.toLowerCase() || lower === `${place} tour package`.toLowerCase() ? null : title;
}

/** One line under the page title, counted the same way as the tabs. */
export function tripsSummary(trips: Trip[], today: string = todayInIndia()): string {
  const count = (tab: TripTab) => tripsForTab(trips, tab, today).length;
  const parts = [
    [count('ACTIVE'), 'active or planning'],
    [count('UPCOMING'), 'upcoming'],
    [count('PAST'), 'past'],
    [count('ARCHIVED'), 'archived'],
  ].filter(([n]) => n).map(([n, label]) => `${n} ${label}`);
  return parts.length > 0 ? parts.join(' · ') : 'No trips yet';
}
