// ITINERARY_READY outcomes (PLAN.md "Trip AI: open places first", T7): a new trip that failed was deleted on the server
// and leaves the store at once; a failed regenerate keeps the old plan (READY).
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { readyEventOutcome } = await loadTs(fileURLToPath(new URL('../src/features/trip/itineraryEvents.ts', import.meta.url)));

// ready
let o = readyEventOutcome({ trip_id: 't1', status: 'READY' });
assert.deepEqual([o.tripId, o.status, o.remove, o.message], ['t1', 'READY', false, undefined]);

// a new trip failed: removed, with the server's reason
o = readyEventOutcome({ trip_id: 't2', status: 'FAILED', deleted: true, reason: 'unreachable',
                        message: "We couldn't reach the trip planner, so this trip wasn't made or counted." });
assert.equal(o.remove, true);
assert.match(o.message, /wasn't made or counted/);

// a regenerate failed: kept, READY again
o = readyEventOutcome({ tripId: 't3', status: 'FAILED', deleted: false });
assert.equal(o.remove, false);
assert.equal(o.itineraryStatus, 'READY');
assert.equal(readyEventOutcome({ status: 'FAILED' }).tripId, null);

console.log('itineraryFailure: ok');
