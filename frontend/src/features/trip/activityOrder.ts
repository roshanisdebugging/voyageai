/** A day's stops in time order (tests/itineraryModel.test.mjs). The server sends them in no particular order. */
import type { Itinerary } from './types';

/** "09:30 AM" or "18:00" as minutes from midnight; null when the slot has no clock time ("As per your event"). */
export function timeMinutes(slot?: string | null): number | null {
  const m = /(\d{1,2}):(\d{2})\s*(AM|PM)?/i.exec(slot || '');
  if (!m) return null;
  const period = m[3]?.toUpperCase();
  const hours = period ? (Number(m[1]) % 12) + (period === 'PM' ? 12 : 0) : Number(m[1]);
  return hours * 60 + Number(m[2]);
}

/** Now in India, as minutes from midnight (the same clock as todayInIndia). */
export function minutesNowInIndia(now: Date = new Date()): number {
  return timeMinutes(now.toLocaleTimeString('en-GB', { timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })) ?? 0;
}

/** A stop without a clock time sorts at noon, as the planner orders it (itinerary_service.parse_time_to_minutes). */
const sortKey = (slot?: string | null): number => timeMinutes(slot) ?? 12 * 60;

export function inTimeOrder(itinerary: Itinerary): Itinerary {
  if (!itinerary?.days) return itinerary;
  return {
    ...itinerary,
    days: itinerary.days.map((d) => ({ ...d, activities: [...(d.activities || [])].sort((a, b) => sortKey(a.timeSlot) - sortKey(b.timeSlot)) })),
  };
}
