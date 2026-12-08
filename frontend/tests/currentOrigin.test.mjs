// The wizard's "Use current location: {city}" chip: only with a fresh, accurate location in India.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
const { currentLocationChip, ORIGIN_LOCATION_MAX_AGE_MS } = await loadTs(join(src, 'features', 'trip', 'currentOrigin.ts'));
const { roundLocation } = await loadTs(join(src, 'voice', 'livekit', 'liveKitMessages.ts'));

let failed = 0;
const check = (name, ok) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${name}`); if (!ok) failed += 1; };

const now = 1_800_000_000_000;
const at = (ageMs, extra = {}) => ({ lat: 22.57, lng: 88.36, accuracy_m: 30, updatedAt: now - ageMs, ...extra });
const city = { name: 'Kolkata' };

check('fresh location: the chip', currentLocationChip(null, at(0), city, now) === 'Use current location: Kolkata');
check('exactly 10 minutes old: still shown', currentLocationChip(null, at(ORIGIN_LOCATION_MAX_AGE_MS), city, now) !== null);
check('older than 10 minutes: no chip', currentLocationChip(null, at(ORIGIN_LOCATION_MAX_AGE_MS + 1), city, now) === null);
check('no location (denied / missing): no chip', currentLocationChip(null, null, city, now) === null);
check('poor accuracy: no chip', currentLocationChip(null, at(0, { accuracy_m: 2000 }), city, now) === null);
check('outside India: no chip', currentLocationChip(null, at(0, { lat: 51.5, lng: -0.1 }), city, now) === null);
check('no city found: no chip', currentLocationChip(null, at(0), null, now) === null);
check('a starting city already chosen: no chip', currentLocationChip({ name: 'Delhi' }, at(0), city, now) === null);
check('voice_context carries when the location was read', roundLocation(at(5000)).at === now - 5000);

if (failed) { console.error(`${failed} failed`); process.exit(1); }
