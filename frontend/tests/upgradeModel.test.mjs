import assert from 'node:assert/strict';
import { loadTs } from './tsload.mjs';

const m = await loadTs('src/components/billing/upgradeModel.ts', {
  '../config/apiConfig': 'export const fetchWithAuth = () => {}; export const getApiBaseUrl = () => "";',
});

const plan = (code, extra = {}) => ({ code, name: code, amount_minor: 29900, currency: 'INR', billing_interval: 'MONTHLY', purchasable: true, features: {}, ...extra });

// price
assert.equal(m.formatPrice(plan('S')), '₹299 / month');
assert.equal(m.formatPrice(plan('A', { amount_minor: 199900, billing_interval: 'YEARLY' })), '₹1,999 / year');
assert.equal(m.formatPrice(plan('P', { amount_minor: 1200, currency: 'USD' })), '$12 / month · cards only');
assert.equal(m.formatPrice(plan('F', { amount_minor: 0, billing_interval: 'NONE' })), 'Free');

// card actions
const base = { plan_code: 'S', status: 'ACTIVE', current_period_end: '2027-01-05T00:00:00Z', cancel_at_period_end: false,
  complimentary: false, scheduled_plan_code: null, scheduled_start_at: null };
const kind = (code, status, extra) => m.planAction(plan(code, extra), { ...base, ...status }).kind;
assert.equal(kind('S', { plan_code: 'FREE_TRIAL', status: 'FREE' }), 'subscribe');
assert.equal(kind('S', {}), 'current');
assert.equal(kind('P', {}), 'switch');
assert.equal(kind('S', { cancel_at_period_end: true }), 'next');
assert.equal(m.planAction(plan('S'), { ...base, status: 'CANCELLED' }).label, 'Start on 5 Jan 2027');
const switching = { cancel_at_period_end: true, scheduled_plan_code: 'P', scheduled_start_at: base.current_period_end };
assert.equal(kind('P', switching), 'scheduled');
assert.equal(kind('S', switching), 'current');
assert.equal(kind('A', switching), 'none');
assert.equal(kind('S', { complimentary: true }), 'current');
assert.equal(kind('P', { complimentary: true }), 'none');
assert.equal(kind('P', {}, { purchasable: false }), 'unavailable');

// usage
assert.equal(m.usageLine('chat_messages', { used: 42, limit: 600, resets_at: '2027-01-01T00:00:00+05:30' }), '42 of 600 messages · resets 1 Jan');
assert.equal(m.usageLine('trips', { used: 3, limit: 5, resets_at: null }), '3 of 5 trips');
assert.equal(m.usageLine('trips', { used: 3, limit: null, resets_at: null }), '3 trips used');

// limit messages
const limit = (feature, resets_at = null) => ({ feature, limit: 3, used: 3, resets_at, detail: 'Your Pro plan...' });
assert.equal(m.limitMessage(limit('chat_messages', '2027-01-01')), 'You ran out of chat messages this month. Upgrade to access more usage!');
assert.equal(m.limitMessage(limit('chat_messages')), 'You ran out of your free chat messages. Upgrade to access more usage!');
assert.equal(m.limitMessage(limit('trips', '2027-01-01')), 'You ran out of trips this month. Upgrade to access more usage!');
assert.equal(m.limitMessage(limit('trips')), 'You ran out of your free trips. Upgrade to access more usage!');
assert.equal(m.limitMessage(limit('trip_max_days')), 'Your plan allows trips of up to 3 days. Upgrade to access longer trips!');
assert.equal(m.limitMessage(limit('other')), "You've reached your plan's limit. Upgrade to access more usage!");

assert.equal(m.limitNotice(429, null).upgrade, false);
assert.equal(m.limitNotice(402, { code: 'PLAN_LIMIT', feature: 'trips', limit: 5, used: 5 }).upgrade, true);
assert.equal(m.limitNotice(500, null), null);

console.log('upgradeModel: ok');
