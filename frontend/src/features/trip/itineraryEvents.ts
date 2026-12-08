/**
 * ITINERARY_READY over the WebSocket (backend/worker.py). PLAN.md "Trip AI: open places first", T7:
 * - READY: the plan is saved (and the trip counted).
 * - FAILED + deleted: a new trip whose generation failed was deleted on the server, nothing saved or counted. It must
 *   leave the trips list and the trip details cache at once (never shown again, not even from the persisted cache).
 * - FAILED without deleted: a regenerate failed; the server kept the old plan and the trip is READY again.
 */
export interface ReadyEventOutcome {
  tripId: string | null;
  status: 'READY' | 'FAILED';
  /** remove the trip from the store (trips + tripDetails) and clear it if selected */
  remove: boolean;
  /** the trip's itineraryStatus to keep in the store when it is not removed */
  itineraryStatus: 'READY';
  /** the server's plain reason, for the notice (FAILED only) */
  message?: string;
}

export function readyEventOutcome(payload: any): ReadyEventOutcome {
  const tripId = payload?.trip_id || payload?.tripId || payload?.id || null;
  const status: 'READY' | 'FAILED' = payload?.status === 'FAILED' ? 'FAILED' : 'READY';
  const remove = status === 'FAILED' && Boolean(payload?.deleted);
  const message = status === 'FAILED' && typeof payload?.message === 'string' ? payload.message : undefined;
  return { tripId, status, remove, itineraryStatus: 'READY', message };
}
