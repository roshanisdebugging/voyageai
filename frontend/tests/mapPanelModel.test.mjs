// The desktop map panel: order, captions, empty lines, the trip-area banner and "Search this area".
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const m = await loadTs(fileURLToPath(new URL('../src/components/map/desktop/mapPanelModel.ts', import.meta.url)));

assert.deepEqual(m.nearestFirst([{ distanceMeters: 900 }, {}, { distanceMeters: 20 }]).map((p) => p.distanceMeters), [20, 900, undefined]);
const ranked = [
  { id: 'preferred', canonicalCategory: 'food', distanceMeters: 900 },
  { id: 'far', distanceMeters: 600 },
  { id: 'other', canonicalCategory: 'food', distanceMeters: 50 },
  { id: 'near', distanceMeters: 150 },
];
assert.deepEqual(m.mapDisplayOrder(ranked).map(p => p.id), ['preferred', 'near', 'far', 'other']);
assert.equal(m.rowDistance(850), '850 m');
assert.equal(m.rowDistance(4200), '4.2 km');
assert.equal(m.rowDistance(undefined), null);
assert.equal(m.listCaption('near', 'Goa'), 'Near you · nearest first');
assert.equal(m.listCaption('trip', 'Goa'), 'Around Goa · distances from the centre');
assert.equal(m.emptyText('hotels', 'near', ''), 'No stays found near you');
assert.equal(m.emptyText('all', 'trip', 'Goa'), 'No places found around Goa');
assert.equal(m.emptyText('food', 'area', 'Goa'), 'No food places found in this area');

assert.equal(m.outsideBanner(0, 10, 'Goa'), null);
assert.equal(m.outsideBanner(10, 10, 'Goa'), 'Outside your Goa trip area');
assert.equal(m.outsideBanner(3, 10, 'Goa'), '3 of 10 places are outside your Goa trip area');
assert.equal(m.outsideBanner(3, 10, ''), null);

const area = m.areaOf({ north: 26.96, south: 26.88, east: 75.88, west: 75.76 });
assert.ok(Math.abs(area.lat - 26.92) < 1e-9 && Math.abs(area.lng - 75.82) < 1e-9);
assert.ok(area.radius > 7000 && area.radius < 8000, String(area.radius));
assert.equal(m.areaOf({ north: 26.9001, south: 26.9, east: 75.8001, west: 75.8 }).radius, 500);
assert.equal(m.areaOf({ north: 37, south: 6, east: 97, west: 68 }).radius, 50000);

const here = { lat: 26.92, lng: 75.82, radius: 5000 };
assert.equal(m.movedAway(here, here), false);
assert.equal(m.movedAway(here, { ...here, lat: 26.923 }), false, 'a nudge');
assert.equal(m.movedAway(here, { ...here, lat: 26.95 }), true, 'panned 3 km');
assert.equal(m.movedAway(here, { ...here, radius: 20000 }), true, 'zoomed out');

assert.equal(m.hasGoogleDetails('ChIJd7zN_thz54gRnr-lPAaywwo'), true);
for (const id of ['poi-26.9-75.8', 'voice-26.9-75.8', 'focus-123456789', 'short']) assert.equal(m.hasGoogleDetails(id), false, id);
assert.equal(m.directionsUrl(26.9, 75.8), 'https://www.google.com/maps/dir/?api=1&destination=26.9,75.8');

console.log('PASS mapPanelModel: order, captions, banner, search area, links');
