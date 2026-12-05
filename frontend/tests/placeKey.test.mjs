// "Saved" and "Added to Day N" belong to one place: destination + ID + name, never the ID alone.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const load = (path) => loadTs(fileURLToPath(new URL(path, import.meta.url)));
const { placeKey, stopIdFor, savedRecord } = await load('../src/features/trip/placeKey.ts');
const { itineraryDayOf } = await load('../src/features/trip/tripArea.ts');

const jaipur = placeKey('Jaipur', 'act_1', 'Amber Fort');
assert.equal(jaipur, placeKey(' jaipur , Rajasthan', 'act_1', 'Amber Fort'), 'same place, however the destination is written');
assert.notEqual(jaipur, placeKey('Mumbai', 'act_1', 'Amber Fort'), 'another destination');
assert.notEqual(jaipur, placeKey('Jaipur', 'act_1', 'Hawa Mahal'), 'the same number given to another place');
assert.match(jaipur, /^hl-[a-z0-9]+-act_1$/);
assert.match(placeKey('जयपुर', 'a/b?c', 'क़िला'), /^[A-Za-z0-9_-]+$/);

const saved = [{ place_id: 'act_1', title: 'Gateway of India' }, { place_id: jaipur, title: 'Amber Fort' }];
assert.equal(savedRecord(saved, { place_id: jaipur, title: 'Amber Fort', legacyId: 'act_1' }), saved[1]);
const elsewhere = { place_id: placeKey('Jaipur', 'act_1', 'Hawa Mahal'), title: 'Hawa Mahal', legacyId: 'act_1' };
assert.equal(savedRecord(saved, elsewhere), undefined, "an old bookmark on the same number doesn't light up");
assert.equal(savedRecord(saved, { place_id: 'x', title: 'Gateway of India', legacyId: 'act_1' }), saved[0], 'old bookmarks still count by name');

assert.notEqual(stopIdFor(jaipur, 'trip_a'), stopIdFor(jaipur, 'trip_b'));
const itinerary = { days: [{ dayNumber: 2, activities: [{ id: stopIdFor(jaipur, 'trip_a'), title: 'Amber Fort' }, { id: 'act_3', title: 'Nahargarh' }] }] };
assert.equal(itineraryDayOf(jaipur, 'Amber Fort', itinerary, 'act_1'), 2);
assert.equal(itineraryDayOf(placeKey('Mumbai', 'act_1', 'Amber Fort'), 'Amber Fort', itinerary, 'act_1'), undefined);
assert.equal(itineraryDayOf('hl-x-act_3', 'Nahargarh', itinerary, 'act_3'), 2, 'added before keys existed');
assert.equal(itineraryDayOf('hl-x-act_3', 'City Palace', itinerary, 'act_3'), undefined);
assert.equal(itineraryDayOf('ChIJabc', 'Nahargarh', { days: [{ dayNumber: 1, activities: [{ id: stopIdFor('ChIJabc', 't'), title: 'Nahargarh' }] }] }), 1);

console.log('PASS placeKey: saved and added state stay with their own place');
