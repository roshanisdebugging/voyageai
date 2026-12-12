// The voice prefill -> wizard -> createTrip payload path (src/voice/uiActions.ts sanitizePrefill,
// src/features/trip/wizardState.ts). The purpose and base area used to be dropped by sanitizePrefill.
// Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
const U = await loadTs(join(src, 'voice', 'uiActions.ts'));
const W = await loadTs(join(src, 'features', 'trip', 'wizardState.ts'));
const P = await loadTs(join(src, 'features', 'trip', 'tripPurpose.ts'));
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };

const TODAY = '2026-11-28';
const BLR = { id: 'ChIJblr', name: 'Bengaluru', city: 'Bengaluru', region: 'Karnataka', country: 'India', latitude: 12.97, longitude: 77.59 };
const KOL = { id: 'ChIJkol', name: 'Kolkata', city: 'Kolkata', region: 'West Bengal', country: 'India', latitude: 22.57, longitude: 88.36 };
const EC = { id: 'ChIJec', name: 'Electronic City', city: 'Bengaluru', region: 'Karnataka', latitude: 12.845, longitude: 77.66 };
const PREFILL = { destination: BLR, origin: KOL, startDate: '2026-12-11', endDate: '2026-12-14', adultsCount: 1, childrenCount: 0,
  customBudgetAmount: 12000, purposeType: 'event', purposeText: 'hackathon ke liye', baseArea: EC };
const initial = () => ({ destination: null, origin: null, startDate: TODAY, endDate: TODAY, adults: 2, children: 0, styles: [],
  budgetAmount: 30000, planCardId: undefined, purposeType: null, purposeText: '', baseArea: null });

for (const [saved, expected] of [
  [undefined, 'MIXED'], [[], 'MIXED'], [['EVERYTHING'], 'MIXED'], [['VEGETARIAN'], 'VEGETARIAN'],
  [['JAIN'], 'VEGETARIAN'], [['VEGAN'], 'VEGETARIAN'], [['NON_VEGETARIAN'], 'NON_VEGETARIAN'],
  [['HALAL'], 'MIXED'], [['GLUTEN_FREE'], 'MIXED'],
]) {
  check('diet default for ' + JSON.stringify(saved), W.defaultTripDiet(saved) === expected);
}
const veg = { ...initial(), destination: BLR, diet: 'VEGETARIAN' };
check('older drafts inherit signup diet', W.applyDraftToState(veg, {}, TODAY).diet === 'VEGETARIAN');
const mixed = W.applyDraftToState(veg, { dietaryPreferences: ['MIXED'] }, TODAY);
check('explicit Mixed survives resume and overrides Veg', W.buildCreateTripPayload(mixed).dietaryPreferences[0] === 'MIXED');

for (const diet of ['VEGETARIAN', 'NON_VEGETARIAN', 'MIXED']) {
  const voice = U.sanitizePrefill({ ...PREFILL, dietaryPreferences: [diet] });
  const state = W.applyDraftToState(veg, voice, TODAY);
  check('voice diet reaches trip payload ' + diet, W.buildCreateTripPayload(state).dietaryPreferences[0] === diet);
}
for (const invalid of [undefined, 'MIXED', ['UNKNOWN'], ['MIXED', 'VEGETARIAN']]) {
  const voice = U.sanitizePrefill({ ...PREFILL, dietaryPreferences: invalid });
  check('invalid voice diet leaves default intact ' + JSON.stringify(invalid), !('dietaryPreferences' in voice));
}
const sp = U.sanitizePrefill(PREFILL);
check('sanitizePrefill keeps purposeType', sp.purposeType === 'event', sp.purposeType);
check('sanitizePrefill keeps purposeText', sp.purposeText === 'hackathon ke liye', sp.purposeText);
check('sanitizePrefill keeps the base area (checked, India only)', sp.baseArea?.name === 'Electronic City' && sp.baseArea.latitude === 12.845);
const leisure = U.sanitizePrefill({ ...PREFILL, purposeType: 'leisure' });
check('leisure: no text, no area', leisure.purposeType === 'leisure' && leisure.purposeText === null && leisure.baseArea === null);
check('an unknown type is dropped (no purpose keys)', !('purposeType' in U.sanitizePrefill({ ...PREFILL, purposeType: 'party' })));
const old = U.sanitizePrefill({ ...PREFILL, purposeType: undefined, purposeText: undefined, baseArea: undefined });
check('an older prefill without a purpose: no purpose keys (the wizard keeps its own)', !('purposeType' in old) && !('baseArea' in old));
check('a bad text is dropped, the type kept', U.sanitizePrefill({ ...PREFILL, purposeText: 'a "quoted" text' }).purposeText === null);
check('an area outside India is dropped', U.sanitizePrefill({ ...PREFILL, baseArea: { name: 'London', latitude: 51.5, longitude: -0.12 } }).baseArea === null);

const st = W.applyDraftToState(initial(), sp, TODAY);
check('wizard state after the voice prefill: purpose, text, area', st.purposeType === 'event' && st.purposeText === 'hackathon ke liye'
  && st.baseArea?.name === 'Electronic City');
const payload = W.buildCreateTripPayload(st);
check('createTrip payload carries purposeType / purposeText / baseArea', payload.purposeType === 'event'
  && payload.purposeText === 'hackathon ke liye' && payload.baseArea?.id === 'ChIJec', JSON.stringify(Object.keys(payload)));
check('payload keys', JSON.stringify(Object.keys(payload).sort()) === JSON.stringify(['adultsCount', 'baseArea', 'budgetAmount',
  'childrenCount', 'destination', 'dietaryPreferences', 'endDate', 'origin', 'purposeText', 'purposeType', 'startDate', 'tripStyle'].sort()), Object.keys(payload).join(','));
check('the rest of the draft as before', payload.destination.name === 'Bengaluru' && payload.origin.name === 'Kolkata'
  && payload.startDate === '2026-12-11' && payload.endDate === '2026-12-14' && payload.adultsCount === 1 && payload.budgetAmount === 12000);

// The review checklist's Purpose row (UI-fixes merge): visible when collapsed, right after Places.
const row = P.purposeReviewRow(st.purposeType, st.baseArea, st.purposeText);
check('review Purpose row after the voice prefill: "Event / Hackathon · near Electronic City", the words as detail',
  row.value === 'Event / Hackathon · near Electronic City' && row.detail === 'hackathon ke liye', JSON.stringify(row));
check('review Purpose row with no purpose: "Not set", "Optional"',
  JSON.stringify(P.purposeReviewRow(null, null, '')) === JSON.stringify({ value: 'Not set', detail: 'Optional' }));
check('review Purpose row for leisure: no area, no detail', JSON.stringify(P.purposeReviewRow('leisure', EC, ''))
  === JSON.stringify({ value: P.purposeSummary('leisure', null) }), JSON.stringify(P.purposeReviewRow('leisure', EC, '')));
// The voice 'submit review' event runs the same handleProceed as the Proceed button: the payload is built from the
// wizard state by buildCreateTripPayload, so the state after a prefill gives the purpose keys (checked above).
const viaVoice = W.buildCreateTripPayload({ ...st, destination: st.destination });
check('voice submit (same handleProceed): purposeType / purposeText / baseArea sent', viaVoice.purposeType === 'event'
  && viaVoice.purposeText === 'hackathon ke liye' && viaVoice.baseArea?.name === 'Electronic City');

const kept = W.applyDraftToState({ ...initial(), purposeType: 'business', purposeText: 'client visit', baseArea: EC },
  { destination: BLR }, TODAY);
check('a draft without purpose keys keeps the values already on the page', kept.purposeType === 'business'
  && kept.purposeText === 'client visit' && kept.baseArea === EC);
const noPurpose = W.buildCreateTripPayload({ ...initial(), destination: BLR });
check('no purpose chosen -> no purpose keys in the payload (as before)', !('purposeType' in noPurpose) && !('baseArea' in noPurpose));

// A voice "nearby outing" (one day): dayPart rides the prefill -> wizard -> payload. Only HALF is sent.
const NEARBY = { destination: BLR, origin: null, startDate: TODAY, endDate: TODAY, adultsCount: 2, childrenCount: 0, customBudgetAmount: 3000 };
check('sanitizePrefill keeps dayPart HALF / FULL', U.sanitizePrefill({ ...NEARBY, dayPart: 'HALF' }).dayPart === 'HALF'
  && U.sanitizePrefill({ ...NEARBY, dayPart: 'FULL' }).dayPart === 'FULL');
check('sanitizePrefill drops an unknown dayPart', U.sanitizePrefill({ ...NEARBY, dayPart: 'NIGHT' }).dayPart === undefined);
const halfState = W.applyDraftToState(initial(), U.sanitizePrefill({ ...NEARBY, dayPart: 'HALF' }), TODAY);
check('wizard state after a HALF prefill', halfState.dayPart === 'HALF');
check('HALF is sent in the createTrip payload', W.buildCreateTripPayload(halfState).dayPart === 'HALF');
const fullState = W.applyDraftToState(initial(), U.sanitizePrefill({ ...NEARBY, dayPart: 'FULL' }), TODAY);
check('FULL is not sent (the server default): payload has no dayPart key', !('dayPart' in W.buildCreateTripPayload(fullState)));
check('a prefill without dayPart: no dayPart key in the payload (every other trip as before)',
  !('dayPart' in W.buildCreateTripPayload(W.applyDraftToState(initial(), U.sanitizePrefill(NEARBY), TODAY))));

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
