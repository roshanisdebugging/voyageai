// Desktop itinerary rules: readable dates, which activity is next, and the saved "duration · reason" text.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { dayLabel, nextActivity, transportDetails } = await loadTs(fileURLToPath(new URL('../src/components/itinerary/desktop/itineraryModel.ts', import.meta.url)));

const today = new Date(2026, 11, 4);
assert.equal(dayLabel('2026-12-20', today), 'Sun 20 Dec');
assert.equal(dayLabel('2027-01-01', today), 'Fri 1 Jan 2027');
assert.equal(dayLabel('', today), null);
assert.equal(dayLabel('soon', today), null);

const act = (id, isDone = false) => ({ id, isDone });
const days = [{ date: '2026-12-03', activities: [act('a', true)] }, { date: '2026-12-04', activities: [act('b', true), act('c')] }];
assert.deepEqual(nextActivity(days, '2026-12-03', '2026-12-04'), { id: 'c', label: 'Next' });
assert.deepEqual(nextActivity(days, '2026-12-03', '2026-12-03'), null, 'everything done today');
assert.deepEqual(nextActivity([{ date: '2026-12-07', activities: [act('x', true), act('y')] }], '2026-12-07', '2026-12-04'), { id: 'y', label: 'First up' });
assert.equal(nextActivity(days, '2026-12-03', '2026-12-30'), null, 'finished trip');
assert.equal(nextActivity([], '2026-12-07', '2026-12-04'), null);

assert.deepEqual(transportDetails('4h 30m · Fast morning train'), { duration: '4h 30m', note: 'Fast morning train' });
assert.deepEqual(transportDetails('about 6 hours'), { duration: 'about 6 hours', note: null });
assert.deepEqual(transportDetails('45 min · Taxi · prepaid counter'), { duration: '45 min', note: 'Taxi · prepaid counter' });
assert.deepEqual(transportDetails('Quickest if booked early'), { duration: null, note: 'Quickest if booked early' });
assert.deepEqual(transportDetails('2 stops, cheapest'), { duration: null, note: '2 stops, cheapest' });
assert.deepEqual(transportDetails(undefined), { duration: null, note: null });

console.log('PASS itineraryModel: readable dates, next activity, duration only when it reads like one');
