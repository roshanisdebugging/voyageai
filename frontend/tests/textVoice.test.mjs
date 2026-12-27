// Typed voice turns (src/voice/textVoice.ts): what is sent, and that every answer becomes the same message MicButton's
// one handler already takes (reply with ui_actions and pending_confirmation, confirm_result, error). Run: npm test
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const { textVoice: T, CONFIRM_UNKNOWN_TEXT, LOGIN_EXPIRED_TEXT } = await loadTs(fileURLToPath(new URL('../src/voice/textVoice.ts', import.meta.url)), {
  '../config/apiConfig': 'export const getApiBaseUrl = () => "http://t"; export const getAuthHeaders = () => ({ Authorization: "Bearer x" }); export const getDefaultFetchOptions = () => ({ credentials: "include" });',
});
const calls = [];
let next;   // (status, body) or an Error
globalThis.fetch = async (url, init) => {
  calls.push({ url, init, body: JSON.parse(init.body) });
  if (next instanceof Error) throw next;
  return { ok: next[0] === 200, status: next[0], json: async () => next[1] };
};
const got = [];
T.onMessage((m) => got.push(m));
const settle = () => new Promise((r) => setTimeout(r, 0));
const context = { screen: '/home', trip_id: 'trip_1', location: { lat: 1, lng: 2, accuracy_m: 9 }, screen_place: null };
const send = async (answer) => { next = answer; got.length = 0; const sent = T.send('conv_1', ' show the map ', context); await settle(); return sent; };

T.close();
assert.equal(calls.length, 0, 'nothing was typed: nothing to end');

const reply = { reply_text: 'Map khol diya.', ui_actions: [{ type: 'navigate', to: '/map' }], action: 'navigate:map', pending_confirmation: { id: 'p1', summary: 's' } };
assert.equal(await send([200, { ok: true, reply }]), true);
assert.equal(calls[0].url, 'http://t/api/voice/text/turn');
assert.equal(calls[0].init.headers.Authorization, 'Bearer x');
assert.deepEqual(calls[0].body, { conversation_id: 'conv_1', text: 'show the map', ...context, voice_language: 'auto' });
assert.equal('user_id' in calls[0].body, false, 'the user is the session, never a field');
assert.equal(got[0].type, 'transcript');
assert.deepEqual(got[1], { ...reply, type: 'reply', turn_id: got[0].turn_id }, 'the whole reply, for the handler that runs ui_actions and the Confirm card');

next = [200, { ok: true, reply }]; got.length = 0;
assert.equal(T.send('conv_1', 'one', context), true);
assert.equal(T.send('conv_1', 'two', context), false, 'one turn at a time');
await settle();
assert.equal(T.send('conv_1', '   ', context), false, 'nothing typed');

await send([200, { ok: false, error: 'voice_busy', message: 'Voice is busy right now. Please try again later.' }]);
assert.deepEqual([got[1].type, got[1].code, got[1].message], ['error', 'voice_busy', 'Voice is busy right now. Please try again later.']);
await send([401, null]);
assert.equal(got[1].message, LOGIN_EXPIRED_TEXT);
await send([500, null]);
assert.match(got[1].message, /Couldn't connect/);
await send(new TypeError('network'));
assert.equal(got[1].type, 'error');
assert.equal(await send([200, { ok: true, reply }]), true, 'a failed turn does not block the next one');

const control = async (kind, answer) => { next = answer; got.length = 0; T[kind]('conv_1', 'p1', 'trip_1'); await settle(); return got[0]; };
const done = await control('confirm', [200, { ok: true, result: { ok: true, reply_text: 'Added.', ui_actions: [{ type: 'refresh', what: 'expenses' }] } }]);
assert.deepEqual(done, { type: 'confirm_result', pending_id: 'p1', ok: true, reply_text: 'Added.', ui_actions: [{ type: 'refresh', what: 'expenses' }] });
assert.deepEqual([calls.at(-1).body.kind, calls.at(-1).body.pending_id, calls.at(-1).body.trip_id], ['confirm', 'p1', 'trip_1']);
assert.equal((await control('cancel', [200, { ok: true, result: { ok: true, reply_text: 'Okay.' } }])).ok, true);
const lost = await control('confirm', new TypeError('network'));
assert.deepEqual([lost.ok, lost.reply_text], [false, CONFIRM_UNKNOWN_TEXT], 'it may have run: never "try again"');

next = [200, { ok: true }];
assert.equal(T.draftDone('conv_1'), true);
assert.equal(calls.at(-1).body.kind, 'draft_done');
got.length = 0;
T.send('conv_1', 'slow one', context);
T.close();
await settle();
assert.equal(got.filter((m) => m.type !== 'transcript').length, 0, 'closed: the late answer is dropped');
assert.deepEqual([calls.at(-1).url, calls.at(-1).body, calls.at(-1).init.keepalive], ['http://t/api/voice/text/end', { conversation_id: 'conv_1' }, true]);

console.log('PASS textVoice: turn, busy, errors, confirm / cancel, close');
