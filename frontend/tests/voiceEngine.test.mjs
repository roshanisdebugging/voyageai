// Step 10, the mic switch (src/voice/voiceEngine.ts): the order of precedence (localStorage override, the server's
// answer, VITE_VOICE_ENGINE only when the route is missing, normal), reading the route's answer, the pending state and
// its 4 s limit, logout, and the fallback to normal when LiveKit can't start (token 403 / 503 / network, room connect).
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
const L = 'livekit', W = 'websocket';
const cases = [
  // [stored, server, env, want, why]
  ['livekit', 'normal', undefined, L, 'override livekit beats the server'],
  ['websocket', 'livekit', 'livekit', W, 'override websocket beats the server'],
  ['normal', 'livekit', undefined, W, 'override "normal" accepted (= websocket)'],
  ['LiveKit', 'livekit', undefined, L, 'unknown override ignored -> the server decides'],
  [null, 'livekit', undefined, L, 'no override: server livekit'],
  [null, 'normal', 'livekit', W, 'no override: server normal beats VITE'],
  [null, 'failed', 'livekit', W, 'route failed -> normal, never VITE'],
  [null, 'missing', 'livekit', L, 'route missing (404, older backend) -> VITE_VOICE_ENGINE'],
  [null, 'missing', 'normal', W, 'route missing, VITE normal'],
  [null, 'missing', undefined, W, 'route missing, no VITE -> normal'],
  [null, 'missing', 'banana', W, 'route missing, unknown VITE -> normal'],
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

// 3. Token answers that fall back to normal
check('fallback on 403 and 503', shouldFallBack(403) && shouldFallBack(503));
check('no fallback on 401 / 429 / 200', !shouldFallBack(401) && !shouldFallBack(429) && !shouldFallBack(200));

// 4. The old resolver still works ("normal" accepted)
check('resolveVoiceEngine: default websocket; normal = websocket', resolveVoiceEngine(undefined, null) === W && resolveVoiceEngine('livekit', 'normal') === W);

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
check('override set: the route is not asked; override wins', asked === 0 && E.currentVoiceEngine() === W);

E.resetVoiceEngine();
const t0 = Date.now();
await E.loadVoiceEngine('usr_c', ask('livekit', 10_000), { stored: null, waitMs: 60 });
check('no answer within the limit -> normal (not stuck pending)', E.currentVoiceEngine() === W && Date.now() - t0 < 1_000);
check('ENGINE_WAIT_MS is 4 s', E.ENGINE_WAIT_MS === 4_000);

E.resetVoiceEngine();
await E.loadVoiceEngine('usr_d', () => Promise.reject(new Error('network')), { stored: null });
check('the route rejects (network) -> normal', E.currentVoiceEngine() === W);

E.resetVoiceEngine();
const slow = E.loadVoiceEngine('usr_e', ask('livekit', 30), { stored: null });
E.resetVoiceEngine();   // logout while asking
await slow;
check('an answer that arrives after logout is dropped', E.currentVoiceEngine() === null);

// The fallback (token 403 / 503 / network, room connect) and "Use tap-to-talk"
await E.loadVoiceEngine('usr_f', ask('livekit'), { stored: null });
check('livekit before the failure', E.currentVoiceEngine() === L);
E.fallBackToNormal();
check('fallBackToNormal -> websocket for this page load', E.currentVoiceEngine() === W);
check('its notice once', E.takeFallbackNotice() === E.LIVE_FALLBACK_TEXT && E.takeFallbackNotice() === null);
check('notice text', E.LIVE_FALLBACK_TEXT === "Live voice isn't available, using tap-to-talk.");
await E.loadVoiceEngine('usr_f', ask('livekit'), { stored: null });
check('the fallback outlasts a repeated load for the same user', E.currentVoiceEngine() === W);
E.resetVoiceEngine();
await E.loadVoiceEngine('usr_g', ask('livekit'), { stored: 'livekit' });
check('logout clears the fallback; the localStorage override can force livekit', E.currentVoiceEngine() === L);
E.fallBackToNormal();
check('... and a failed start still falls back to normal (the backend refused)', E.currentVoiceEngine() === W);
E.resetVoiceEngine();
await E.loadVoiceEngine('usr_h', ask('livekit'), { stored: null });
E.switchToTapToTalk();
check('Use tap-to-talk: normal, no notice', E.currentVoiceEngine() === W && E.takeFallbackNotice() === null);
off();
E.resetVoiceEngine();

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
