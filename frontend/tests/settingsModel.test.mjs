// The desktop Settings page: addresses, the stock photo, preference chips, saved prices and the voice sample.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const m = await loadTs(fileURLToPath(new URL('../src/components/more/desktop/settingsModel.ts', import.meta.url)));

assert.equal(m.sectionFrom('/more'), 'profile');
assert.equal(m.sectionFrom('/more/voice'), 'voice');
assert.equal(m.sectionFrom('/more/saved/'), 'saved');
assert.equal(m.sectionFrom('/more/nonsense'), 'profile');
for (const s of m.SECTIONS) assert.equal(m.sectionFrom(m.sectionPath(s.id)), s.id);

assert.equal(m.ownPhoto('https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=400'), null);
assert.equal(m.ownPhoto('https://example.org/me.jpg'), 'https://example.org/me.jpg');
assert.equal(m.ownPhoto(''), null);
assert.equal(m.displayName({ firstName: 'Asha', lastName: 'Rao' }), 'Asha Rao');
assert.equal(m.displayName({ firstName: '' }, 'asha@example.org'), 'asha');
assert.equal(m.displayName(null), '—');
assert.equal(m.initials('Asha K Rao'), 'AR');
assert.equal(m.initials('asha'), 'A');
assert.equal(m.initials('—'), '?');
assert.equal(m.memberSince('2026-11-12T10:00:00Z'), '12 November 2026');
assert.equal(m.memberSince('soon'), null);

const diet = m.PREF_GROUPS.find((g) => g.field === 'dietaryPreferences');
assert.equal(m.optionsFor(diet, []).length, 4);
assert.deepEqual(m.optionsFor(diet, ['GLUTEN_FREE']).at(-1), { id: 'GLUTEN_FREE', label: 'Gluten free' });
assert.deepEqual(m.toggled(['A'], 'B'), ['A', 'B']);
assert.deepEqual(m.toggled(['A', 'B'], 'A'), ['B']);

assert.equal(m.savedPrice(undefined), 'Price not listed');
assert.equal(m.savedPrice('—'), 'Price not listed');
assert.equal(m.savedPrice('₹1500'), 'Est. ₹1,500');
assert.equal(m.savedPrice('₹0'), 'Free entry');
assert.equal(m.savedPrice('₹500 - ₹1,500'), '₹500 - ₹1,500');
assert.deepEqual(m.savedCoords([26.9, 75.8]), [26.9, 75.8]);
assert.equal(m.savedCoords([0, 0]), null);
assert.equal(m.savedCoords(undefined), null);

assert.equal(m.voiceSample('hi').code, 'hi-IN');
assert.equal(m.voiceSample('auto').code, 'en-IN');
assert.equal(m.voiceSample('bn').code, 'bn-IN');
console.log('settingsModel: all passed');
