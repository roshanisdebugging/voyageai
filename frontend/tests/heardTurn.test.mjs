// The voice strip's rule: the latest words heard, then the action of the reply to that turn.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { nextTurn } = await loadTs(fileURLToPath(new URL('../src/voice/heardTurn.ts', import.meta.url)));

const heard = nextTurn(null, { type: 'transcript', turn_id: 'utt-1', text: ' nayi trip banani hai ' });
assert.deepEqual(heard, { turnId: 'utt-1', text: 'nayi trip banani hai', action: null });
assert.equal(nextTurn(heard, { type: 'transcript', turn_id: 'utt-2', text: '' }), heard, 'nothing heard keeps the last words');
assert.equal(nextTurn(heard, { type: 'reply', turn_id: 'utt-9', action: 'answer' }), heard, "another turn's reply");
assert.equal(nextTurn(heard, { type: 'reply', turn_id: 'utt-1', action: 'navigate:plan_trip' }).action, 'navigate:plan_trip');
assert.equal(nextTurn(heard, { type: 'reply', turn_id: 'utt-2', ids: ['utt-1', 'utt-2'], action: 'answer' }).action, 'answer');
assert.equal(nextTurn(null, { type: 'reply', turn_id: 'utt-1', action: 'answer' }), null);

console.log('PASS heardTurn: latest words, action of its own reply only');
