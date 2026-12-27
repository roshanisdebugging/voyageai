// Step 10, the mic switch (src/voice/voiceEngine.ts): the order of precedence (localStorage override, the server's
// answer, VITE_VOICE_ENGINE only when the route is missing, text), reading the route's answer, the pending state and
// its 4 s limit, logout, and the fallback to typing when LiveKit can't be used (which paths reach it: liveKitFallback.test.mjs).
// Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };
const J = (v) => JSON.stringify(v);

const E = await loadTs(join(src, 'voice', 'voiceEngine.ts'));
const { chooseEngine, readServerAnswer, resolveVoiceEngine, shouldFallBack } = E;

// 1. The order of precedence
const L = 'livekit', T = 'text';
const cases = [
  // [stored, server, env, want, why]
  ['livekit', 'normal', undefined, L, 'override livekit beats the server'],
  ['websocket', 'livekit', 'livekit', T, 'an old override "websocket" now means text, and beats the server'],
  ['normal', 'livekit', undefined, T, 'an old override "normal" accepted (= text)'],
  ['text', 'livekit', 'livekit', T, 'override text beats the server'],
  ['LiveKit', 'livekit', undefined, L, 'unknown override ignored -> the server decides'],
  [null, 'livekit', undefined, L, 'no override: server livekit'],
  [null, 'normal', 'livekit', T, 'no override: server normal beats VITE'],
  [null, 'failed', 'livekit', T, 'route failed -> text, never VITE'],
  [null, 'missing', 'livekit', L, 'route missing (404, older backend) -> VITE_VOICE_ENGINE'],
  [null, 'missing', 'normal', T, 'route missing, VITE normal'],
  [null, 'missing', undefined, T, 'route missing, no VITE -> text'],
  [null, 'missing', 'banana', T, 'route missing, unknown VITE -> text'],
];
for (const [stored, server, env, want, why] of cases) {
  check(`precedence: ${why}`, chooseEngine(stored, server, env) === want, chooseEngine(stored, server, env));
}

// 2. The route's answer
check('200 {engine: livekit} -> livekit', readServerAnswer(200, { engine: 'livekit' }) === 'livekit');
check('200 {engine: normal} -> normal', readServerAnswer(200, { engine: 'normal' }) === 'normal');
check('404 -> missing', readServerAnswer(404, null) === 'missing');
check('401 / 429 / 500 / 503 -> failed', [401, 429, 500, 503].every((s) => readServerAnswer(s, { engine: 'livekit' }) === 'failed'));
check('a bad body -> failed', [null, 'x', {}, { engine: 'LIVEKIT' }].every((b) => readServerAnswer(200, b) === 'failed'));

// 3. Token answers that fall back to typing
check('fallback on 403 and 503', shouldFallBack(403) && shouldFallBack(503));
check('fallback on 429 (too many voice sessions) and any other refusal', [400, 404, 429, 500, 502].every(shouldFallBack));
check('no fallback on 401 (typing needs the login too) / 200', !shouldFallBack(401) && !shouldFallBack(200));

// 4. The old resolver still works ("normal" accepted)
check('resolveVoiceEngine: default text; normal = text', resolveVoiceEngine(undefined, null) === T && resolveVoiceEngine('livekit', 'normal') === T);

// 5. The store: pending, the answer, the override not asking, the 4 s limit, logout, the fallback
let calls = 0;
const off = E.subscribeVoiceEngine(() => { calls++; });
E.resetVoiceEngine();
check('pending (null) before the answer', E.currentVoiceEngine() === null);
let asked = 0;
const ask = (answer, ms = 5) => () => { asked++; return new Promise((r) => setTimeout(() => r(answer), ms)); };
const p = E.loadVoiceEngine('usr_a', ask('livekit'), { stored: null, env: undefined });
check('still pending while asking', E.currentVoiceEngine() === null);
await p;
check('server livekit -> livekit, listeners told', E.currentVoiceEngine() === L && calls >= 2 && asked === 1);
await E.loadVoiceEngine('usr_a', ask('normal'), { stored: null });
check('the same user is not asked again', asked === 1 && E.currentVoiceEngine() === L);

E.resetVoiceEngine();
check('logout: pending again', E.currentVoiceEngine() === null);
asked = 0;
await E.loadVoiceEngine('usr_b', ask('livekit'), { stored: 'websocket' });
check('override set: the route is not asked; override wins', asked === 0 && E.currentVoiceEngine() === T);

E.resetVoiceEngine();
const t0 = Date.now();
await E.loadVoiceEngine('usr_c', ask('livekit', 10_000), { stored: null, waitMs: 60 });
check('no answer within the limit -> text (not stuck pending)', E.currentVoiceEngine() === T && Date.now() - t0 < 1_000);
check('ENGINE_WAIT_MS is 4 s', E.ENGINE_WAIT_MS === 4_000);

E.resetVoiceEngine();
await E.loadVoiceEngine('usr_d', () => Promise.reject(new Error('network')), { stored: null });
check('the route rejects (network) -> text', E.currentVoiceEngine() === T);

E.resetVoiceEngine();
const slow = E.loadVoiceEngine('usr_e', ask('livekit', 30), { stored: null });
E.resetVoiceEngine();   // logout while asking
await slow;
check('an answer that arrives after logout is dropped', E.currentVoiceEngine() === null);

// The fallback to typing, and the way back
await E.loadVoiceEngine('usr_f', ask('livekit'), { stored: null });
check('livekit before the failure; nothing to go back to', E.currentVoiceEngine() === L && !E.canRetryLiveVoice());
E.fallBackToText();
check('fallBackToText -> text for this page load', E.currentVoiceEngine() === T);
check('its notice once', E.takeFallbackNotice() === E.LIVE_FALLBACK_TEXT && E.takeFallbackNotice() === null);
check('notice text', E.LIVE_FALLBACK_TEXT === "Live voice isn't available. You can type instead.");
await E.loadVoiceEngine('usr_f', ask('livekit'), { stored: null });
check('the fallback outlasts a repeated load for the same user', E.currentVoiceEngine() === T);
E.fallBackToText('No microphone found on this device.');
check('a reason of its own is the notice', E.takeFallbackNotice() === 'No microphone found on this device.');
check('the way back is offered', E.canRetryLiveVoice());
const before = calls;
E.retryLiveVoice();
check('Back to the mic: livekit again, listeners told once', E.currentVoiceEngine() === L && calls === before + 1 && !E.canRetryLiveVoice());
E.resetVoiceEngine();
await E.loadVoiceEngine('usr_g', ask('livekit'), { stored: 'livekit' });
check('logout clears the fallback; the localStorage override can force livekit', E.currentVoiceEngine() === L);
E.fallBackToText();
check('... and a failed start still falls back to text (the backend refused)', E.currentVoiceEngine() === T);
E.resetVoiceEngine();
await E.loadVoiceEngine('usr_h', ask('normal'), { stored: null });
E.retryLiveVoice();
check('text by the server\'s choice: no way back offered, none taken', !E.canRetryLiveVoice() && E.currentVoiceEngine() === T);
off();
E.resetVoiceEngine();

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
