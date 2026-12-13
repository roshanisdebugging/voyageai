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

const act = (id, isDone = false, timeSlot = '04:00 PM') => ({ id, isDone, timeSlot });
const days = [{ date: '2026-12-03', activities: [act('a', true)] }, { date: '2026-12-04', activities: [act('b', true), act('c')] }];
assert.deepEqual(nextActivity(days, '2026-12-03', '2026-12-04', 600), { id: 'c', label: 'Next' });
assert.deepEqual(nextActivity(days, '2026-12-03', '2026-12-03', 600), null, 'everything done today');
assert.deepEqual(nextActivity([{ date: '2026-12-07', activities: [act('x', true), act('y')] }], '2026-12-07', '2026-12-04', 1400), { id: 'y', label: 'First up' });
assert.equal(nextActivity(days, '2026-12-03', '2026-12-30', 600), null, 'finished trip');
assert.equal(nextActivity([], '2026-12-07', '2026-12-04', 600), null);

const { timeMinutes, minutesNowInIndia, inTimeOrder } = await loadTs(fileURLToPath(new URL('../src/features/trip/activityOrder.ts', import.meta.url)));
assert.equal(timeMinutes('12:00 PM'), 720);
assert.equal(timeMinutes('12:15 AM'), 15);
assert.equal(timeMinutes('18:00'), 1080);
assert.equal(timeMinutes('As per your event'), null);
assert.equal(minutesNowInIndia(new Date('2026-12-13T07:51:00Z')), 801, '13:21 in India');

const shuffled = ['04:30 PM', '12:00 PM', '02:30 PM', '10:00 AM'].map((t, i) => act(String(i), false, t));
const sorted = inTimeOrder({ days: [{ date: '2026-12-13', activities: shuffled }] }).days;
assert.deepEqual(sorted[0].activities.map((a) => a.timeSlot), ['10:00 AM', '12:00 PM', '02:30 PM', '04:30 PM']);
assert.deepEqual(nextActivity(sorted, '2026-12-13', '2026-12-13', 801), { id: '2', label: 'Next' }, '14:30 before 16:30 at 13:21');
assert.equal(nextActivity(sorted, '2026-12-13', '2026-12-13', 1000), null, 'all started');
const event = inTimeOrder({ days: [{ date: '2026-12-13', activities: [act('p', false, '04:00 PM'), act('e', false, 'As per your event'), act('t', false, '08:30 AM')] }] }).days;
assert.deepEqual(event[0].activities.map((a) => a.id), ['t', 'e', 'p']);
assert.deepEqual(nextActivity(event, '2026-12-13', '2026-12-13', 600), { id: 'p', label: 'Next' }, 'no clock time is never next');

assert.deepEqual(transportDetails('4h 30m · Fast morning train'), { duration: '4h 30m', note: 'Fast morning train' });
assert.deepEqual(transportDetails('about 6 hours'), { duration: 'about 6 hours', note: null });
assert.deepEqual(transportDetails('45 min · Taxi · prepaid counter'), { duration: '45 min', note: 'Taxi · prepaid counter' });
assert.deepEqual(transportDetails('Quickest if booked early'), { duration: null, note: 'Quickest if booked early' });
assert.deepEqual(transportDetails('2 stops, cheapest'), { duration: null, note: '2 stops, cheapest' });
assert.deepEqual(transportDetails(undefined), { duration: null, note: null });

console.log('PASS itineraryModel: readable dates, next activity, duration only when it reads like one');
