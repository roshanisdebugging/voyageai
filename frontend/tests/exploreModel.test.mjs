// Explore rules: category filtering and counts, the empty line, prices, event dates and the spotlight picture.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { placesIn, eventsIn, countIn, emptyTitle, placePrice, eventPrice, eventDate, spotlightPhoto } =
  await loadTs(fileURLToPath(new URL('../src/components/explore/exploreModel.ts', import.meta.url)));

const places = [
  { id: 'a', title: 'Fort', category: 'Sights', tag: 'Heritage', photos: ['/api/place-photo/a.jpg'], photoSource: 'wikipedia' },
  { id: 'b', title: 'Thali', category: 'Food', tag: 'Culinary', photos: ['/api/place-photo/b.jpg'], photoSource: 'pexels' },
  { id: 'c', title: 'Walk', category: 'Culture', tag: 'Must Visit', photos: [] },
];
const events = [{ id: 'e', title: 'Fair' }];
const names = (list) => list.map((p) => p.title);

assert.deepEqual(names(placesIn(places, 'All')), ['Fort', 'Thali', 'Walk']);
assert.deepEqual(names(placesIn(places, 'Food')), ['Thali']);
assert.deepEqual(placesIn(places, 'Events'), []);
assert.equal(eventsIn(events, 'Food').length, 0);
assert.deepEqual(['All', 'Events', 'Nightlife', 'Culture'].map((c) => countIn(places, events, c)), [4, 1, 0, 1]);
assert.equal(emptyTitle('Nightlife', 'Lohana South', true), 'No nightlife found near Lohana South');
assert.equal(emptyTitle('Food', 'Jaipur', false), 'No food places found in Jaipur');
assert.equal(emptyTitle('All', '', true), 'No places found');
assert.deepEqual([0, 1500, undefined, -1].map(placePrice), ['Free entry', 'Est. ₹1,500', 'Price not listed', 'Price not listed']);
assert.deepEqual([0, 250, null].map(eventPrice), ['Free entry', '₹250 per ticket', 'Price not listed']);
assert.equal(eventDate('someday'), 'someday');
assert.equal(eventDate(''), null);
assert.ok(!eventDate('2999-12-09').includes('2999-12'), 'no raw ISO date');

const trip = { destination: { name: 'Jaipur, Rajasthan' }, coverMedia: { url: '/api/place-photo/cover.jpg', provider: 'pexels' } };
assert.equal(spotlightPhoto('Jaipur', trip, places).url, '/api/place-photo/cover.jpg');
assert.equal(spotlightPhoto('Jaipur', trip, places).caption, null);
assert.equal(spotlightPhoto('Goa', trip, places).caption, 'Pictured: Thali', 'the last place that has a picture');
assert.equal(spotlightPhoto('Goa', null, [places[2]]), null);

console.log('PASS exploreModel: categories, counts, empty line, prices, dates, spotlight picture');
