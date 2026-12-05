// My Trips rules: which tab a trip sits in, which one is featured, the chip, the countdown and the summary line.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { tripsForTab, defaultTripTab, orderedForTab, featuredTripId, tripPhase, statusChip, countdown, distinctTitle, tripsSummary } =
  await loadTs(fileURLToPath(new URL('../src/components/trips/tripsModel.ts', import.meta.url)));

const today = '2026-12-04';
const trip = (id, startDate, endDate, status = 'PLANNING') => ({ id, startDate, endDate, status, title: 'Goa Tour Package', destination: { name: 'Goa' } });
const trips = [
  trip('later', '2027-01-10', '2027-01-12'),
  trip('now', '2026-12-03', '2026-12-06'),
  trip('soon', '2026-12-09', '2026-12-11'),
  trip('old', '2026-05-01', '2026-05-03', 'COMPLETED'),
  trip('recent', '2026-11-01', '2026-11-03'),
  trip('shelved', '2026-12-20', '2026-12-22', 'ARCHIVED'),
];
const ids = (list) => list.map((t) => t.id);
const [later, now, soon, old, recent, shelved] = trips;

assert.deepEqual(ids(tripsForTab(trips, 'ACTIVE', today)), ['now'], 'only trips that have started');
assert.deepEqual(ids(orderedForTab(trips, 'ACTIVE', today)), ['now'], 'desktop shows the same trips');
assert.deepEqual(ids(orderedForTab(trips, 'UPCOMING', today)), ['soon', 'later'], 'desktop: soonest first');
assert.deepEqual(ids(tripsForTab([trip('today', today, today), trip('undated', '', '')], 'ACTIVE', today)), ['today', 'undated']);
assert.deepEqual(ids(tripsForTab([trip('confirmed', '2026-12-01', '2026-12-08', 'CONFIRMED')], 'ACTIVE', today)), ['confirmed']);
assert.equal(defaultTripTab(trips, today), 'ACTIVE');
assert.equal(defaultTripTab([soon, later].filter(Boolean), today), 'UPCOMING');
assert.equal(defaultTripTab([], today), 'ACTIVE');
assert.deepEqual(ids(orderedForTab(trips, 'PAST', today)), ['recent', 'old'], 'newest first');
assert.deepEqual(ids(tripsForTab(trips, 'UPCOMING', today)), ['later', 'soon'], 'a planning trip ahead is upcoming');
assert.deepEqual(ids(tripsForTab(trips, 'ARCHIVED', today)), ['shelved']);

// selectCurrentTripId reads the real date, so these two sit far in the future.
const ahead = [trip('b', '2999-03-01', '2999-03-04'), trip('a', '2999-01-01', '2999-01-04')];
assert.equal(featuredTripId(ahead, 'ACTIVE'), 'a');
assert.equal(featuredTripId(ahead, 'PAST'), null);
assert.equal(featuredTripId([], 'ACTIVE'), null);

assert.deepEqual([now, soon, old, recent, shelved].map((t) => tripPhase(t, today)), ['travelling', 'ahead', 'past', 'past', 'shelved']);
assert.deepEqual([now, soon, recent, shelved].map((t) => statusChip(t, today)), ['Travelling', 'Upcoming', 'Completed', 'Archived']);
assert.equal(countdown(now, today), 'Day 2 of 4');
assert.equal(countdown(soon, today), 'In 5 days');
assert.equal(countdown(later, today), 'In 37 days');
assert.equal(countdown(old, today), null);
assert.equal(countdown(shelved, today), null);

assert.equal(distinctTitle(now), null, 'the default title only repeats the destination');
assert.equal(distinctTitle({ ...now, title: 'goa' }), null);
assert.equal(distinctTitle({ ...now, title: 'Beach week' }), 'Beach week');

assert.equal(tripsSummary(trips, today), '1 active · 2 upcoming · 2 past · 1 archived');
assert.equal(tripsSummary([], today), 'No trips yet');

console.log('PASS tripsModel: tabs, order, featured trip, chip, countdown, titles, summary');
