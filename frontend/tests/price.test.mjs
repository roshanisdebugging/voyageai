// Cost labels: "Free" only for a known 0; anything unknown is "Price not listed".
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { knownAmount, priceText, stopCostText } = await loadTs(fileURLToPath(new URL('../src/utils/price.ts', import.meta.url)));

assert.deepEqual([0, 500, '250', undefined, null, '', 'ask at gate', -1, NaN].map(knownAmount), [0, 500, 250, null, null, null, null, null, null]);
assert.deepEqual([0, 1500, undefined, null].map((v) => priceText(v)), ['Free', '₹1,500', 'Price not listed', 'Price not listed']);
assert.equal(stopCostText({ estimatedCostInr: 0, description: 'Curated spot: Amber Fort at Amer' }), 'Price not listed', 'added without a price');
assert.equal(stopCostText({ estimatedCostInr: 0, description: 'A garden walk.' }), 'Free');
assert.equal(stopCostText({ estimatedCostInr: 400, description: 'Curated spot: Amber Fort at Amer' }), '₹400');
assert.equal(stopCostText({}), 'Price not listed');

console.log('PASS price: free only when known, unlisted otherwise');
