import assert from 'node:assert/strict';
import { loadTs } from './tsload.mjs';

const store = new Map();
globalThis.localStorage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: (k) => store.delete(k),
};

const persist = await loadTs('src/store/cache/persist.ts');
const KEY = persist.CACHE_STORAGE_KEY;

const billing = {
  data: [{ code: 'STANDARD_MONTHLY', name: 'Standard' }],
  isInitialized: true, loading: true, error: 'boom', lastFetchedAt: 123,
  status: { plan_code: 'STANDARD_MONTHLY', status: 'ACTIVE' },
  statusError: 'old error', statusFresh: true,
};

// saved: plans and the user's plan, never an error or the "fresh" flag
const middleware = persist.persistMiddleware({ getState: () => ({ billing }) })((a) => a);
persist.setCacheOwner('user_1');
middleware({ type: 'billing/test' });
await new Promise((resolve) => setTimeout(resolve, 650));
const saved = JSON.parse(store.get(KEY));
assert.equal(saved.cacheVersion, 3); // 3: itinerary activities carry hoursStatus
assert.equal(saved.ownerUserId, 'user_1');
assert.deepEqual(Object.keys(saved.slices.billing).sort(), ['data', 'isInitialized', 'lastFetchedAt', 'status']);

// loaded: shown at once, but not trusted
const loaded = persist.loadPersistedState().billing;
assert.equal(loaded.data[0].code, 'STANDARD_MONTHLY');
assert.equal(loaded.status.plan_code, 'STANDARD_MONTHLY');
assert.equal(loaded.statusFresh, false);
assert.equal(loaded.statusError, null);
assert.equal(loaded.loading, false);
assert.equal(loaded.error, null);

// an older cache version is discarded (2 = before hoursStatus, 1 = older)
for (const old of [1, 2]) {
  store.set(KEY, JSON.stringify({ ...saved, cacheVersion: old }));
  assert.equal(persist.loadPersistedState(), undefined);
  assert.equal(store.has(KEY), false);
}

// purge removes it
store.set(KEY, JSON.stringify(saved));
persist.clearPersistedCache();
assert.equal(store.has(KEY), false);

console.log('billingCache: ok');
