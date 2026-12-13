/** Pure rules of the desktop itinerary (tests/itineraryModel.test.mjs). Nothing is guessed: unknown stays unknown. */
import { MONTHS, parseISODate } from '../../home/tripDates';
import type { ItineraryDay } from '../../../features/trip/types';
import { timeMinutes } from '../../../features/trip/activityOrder';

const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

/** "Sun 20 Dec" ("Sun 20 Dec 2027" outside the current year); null when the date can't be read. */
export function dayLabel(iso?: string | null, today: Date = new Date()): string | null {
  const d = parseISODate(iso);
  if (!d) return null;
  const year = d.getFullYear() === today.getFullYear() ? '' : ` ${d.getFullYear()}`;
  return `${WEEKDAYS[d.getDay()]} ${d.getDate()} ${MONTHS[d.getMonth()]}${year}`;
}

/**
 * The activity to point at: while the trip is on, the earliest one of today that isn't done and hasn't started yet
 * (a stop with no clock time is never "next"); before the trip, the first one of day 1 that isn't done. Otherwise
 * (finished trip, nothing left today) none. `days` hold their activities in time order.
 */
export function nextActivity(days: ItineraryDay[], startDate: string | undefined, today: string, nowMinutes: number): { id: string; label: 'Next' | 'First up' } | null {
  const current = days.find((d) => d.date === today);
  const day = current ?? (startDate && startDate > today ? days[0] : undefined);
  const stop = day?.activities.find((a) => !a.isDone && (!current || (timeMinutes(a.timeSlot) ?? -1) > nowMinutes));
  return stop ? { id: stop.id, label: current ? 'Next' : 'First up' } : null;
}

const DURATION = /^(?:~|about |approx\.? )?\d+(?:\.\d+)?\s*(?:h|hr|hrs|hour|hours|m|min|mins|minutes)\b[\d\s.a-z~–-]*$/i;

/**
 * A suggested way there is saved as "duration · reason" in one text field, either part possibly missing.
 * The first part counts as the duration only when it reads like one.
 */
export function transportDetails(text?: string | null): { duration: string | null; note: string | null } {
  if (!text?.trim()) return { duration: null, note: null };
  const [first, ...rest] = text.split(' · ');
  if (first.length <= 24 && DURATION.test(first.trim())) {
    return { duration: first.trim(), note: rest.join(' · ').trim() || null };
  }
  return { duration: null, note: text.trim() };
}
