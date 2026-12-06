import assert from 'node:assert/strict';
import { loadTs } from './tsload.mjs';

const { parsePlanLimit } = await loadTs('src/services/billingApi.ts', {
  '../config/apiConfig': 'export const fetchWithAuth = () => {}; export const getApiBaseUrl = () => "";',
});

const body = { detail: 'used up', code: 'PLAN_LIMIT', feature: 'trips', limit: 5, used: 5, resets_at: null, upgrade_to: 'PRO_MONTHLY' };

assert.deepEqual(parsePlanLimit(402, body), { feature: 'trips', limit: 5, used: 5, resets_at: null, detail: 'used up' });
assert.equal(parsePlanLimit(402, { detail: 'pay' }), null);
assert.equal(parsePlanLimit(403, body), null);
assert.equal(parsePlanLimit(402, null), null);
assert.equal(parsePlanLimit(402, 'oops'), null);

console.log('billingApi: ok');
