// No path ends at a dead mic: every way a LiveKit session can fail to start, or break, lands on the text input with its
// reason (src/voice/livekit/liveKitVoice.ts -> voiceEngine.fallBackToText). livekit-client and the clock are fakes.
// Run from frontend/: npm test
import { register } from 'node:module';
import { dirname, join } from 'node:path';
import { mock } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };
console.info = console.warn = console.error = () => {};   // the session's own log lines

// import('livekit-client') -> globalThis.__lk, or a failed load while it is null (a new module each time)
register('data:text/javascript,' + encodeURIComponent(`let n = 0;
export const resolve = (s, c, next) => s !== 'livekit-client' ? next(s, c) : { shortCircuit: true, format: 'module',
  url: 'data:text/javascript,' + encodeURIComponent('if (!globalThis.__lk) throw new Error("blocked"); const l = globalThis.__lk; '
    + 'export const { Room, RoomEvent, Track, AudioPresets, createLocalAudioTrack } = l; //' + n++) };`));

const named = (name, message = 'x') => Object.assign(new Error(message), { name });
const F = {};                       // what the fakes do in this case
let rooms = [], micsStopped = 0;
class Room {
  constructor() { this.on_ = {}; this.options = {}; this.state = 'connected'; this.canPlaybackAudio = true; this.remoteParticipants = new Map(); rooms.push(this);
    this.localParticipant = { identity: 'me', publishTrack: async () => { if (F.publish) throw F.publish; }, publishData: async () => {} }; }
  static getLocalDevices = async () => [];
  on(e, fn) { (this.on_[e] ??= []).push(fn); return this; }
  off(e, fn) { this.on_[e] = (this.on_[e] ?? []).filter((f) => f !== fn); return this; }
  fire(e, ...a) { (this.on_[e] ?? []).forEach((f) => f(...a)); }
  prepareConnection = async () => {};
  connect = async () => { if (F.connect) throw F.connect; if (F.agent) this.remoteParticipants.set('agent', { identity: 'agent', isAgent: true }); };
  startAudio = async () => {};
  disconnect = async () => {};
}
const lk = {
  Room, RoomEvent: new Proxy({}, { get: (_, k) => String(k) }), Track: { Source: { Microphone: 'mic' }, Kind: { Audio: 'audio' } },
  AudioPresets: new Proxy({}, { get: () => ({ maxBitrate: 1 }) }),
  createLocalAudioTrack: async () => {
    if (F.mic === 'ignored') return new Promise((r) => { F.allowLater = () => r(track()); });
    if (F.mic) throw F.mic;
    return track();
  },
};
const track = () => ({ mediaStreamTrack: { getSettings: () => ({}) }, stop() { micsStopped++; }, getRTCStatsReport: async () => undefined });

globalThis.window = { isSecureContext: true, location: { search: '' } };
Object.defineProperty(globalThis, 'navigator', { value: { mediaDevices: { getUserMedia() {} } }, configurable: true });
globalThis.fetch = async () => { if (F.token instanceof Error) throw F.token; return { ok: !F.token, status: F.token || 200, json: async () => ({ url: 'wss://x', token: 't' }) }; };

const E = globalThis.__engine = await loadTs(join(src, 'voice', 'voiceEngine.ts'));
const { liveKitVoice: V } = await loadTs(join(src, 'voice', 'livekit', 'liveKitVoice.ts'), {
  '../voiceEngine': 'export const { fallBackToText, LIVE_FALLBACK_TEXT, shouldFallBack } = globalThis.__engine;',
  '../../config/apiConfig': 'export const getApiBaseUrl = () => ""; export const getAuthHeaders = () => ({}); export const getDefaultFetchOptions = () => ({});',
});
const sleep = ((st) => (ms) => new Promise((r) => st(r, ms)))(setTimeout);   // the real clock
mock.timers.enable({ apis: ['setTimeout', 'setInterval', 'Date'] });
const flush = async () => { for (let i = 0; i < 30; i++) await new Promise((r) => setImmediate(r)); };

/** A tap with these fakes; `then` acts on the live session. The engine after it, and the reason shown. */
async function tap(fakes, then) {
  for (const k of Object.keys(F)) delete F[k];
  Object.assign(F, fakes);
  rooms = [];
  E.resetVoiceEngine();
  await E.loadVoiceEngine('usr', async () => 'livekit', { stored: null });
  V.toggle();
  for (let i = 0; i < 40 && V.getState().phase === 'connecting'; i++) await sleep(5);   // a module load is real I/O
  await then?.(rooms[0]);
  await flush();
  return { engine: E.currentVoiceEngine(), why: E.takeFallbackNotice(), phase: V.getState().phase, notice: V.getState().notice?.text };
}
const lands = (name, r, why) => check(`${name} -> text, with the reason`, r.engine === 'text' && r.phase === 'idle' && why.test(r.why ?? ''), JSON.stringify(r));
const data = (room, msg) => room.fire('DataReceived', new TextEncoder().encode(JSON.stringify(msg)), { identity: 'agent' }, undefined, 'voice_control');

// ---- the start
globalThis.__lk = null;
lands('the LiveKit script fails to load', await tap({}), /Live voice isn't available/);
globalThis.__lk = lk;
lands('token 403 (allowlist, or MIC_OPTION off)', await tap({ token: 403 }), /Live voice isn't available/);
lands('token 503', await tap({ token: 503 }), /Live voice isn't available/);
lands('token 429 (too many voice sessions)', await tap({ token: 429 }), /Too many voice sessions/);
lands('token 500', await tap({ token: 500 }), /Live voice isn't available/);
lands('token request: network / timeout', await tap({ token: named('TimeoutError') }), /Live voice isn't available/);
lands('mic blocked', await tap({ mic: named('NotAllowedError') }), /Allow mic permission/);
lands('no microphone', await tap({ mic: named('NotFoundError') }), /No microphone/);
lands('mic busy / broken', await tap({ mic: named('NotReadableError') }), /Couldn't start the mic/);
micsStopped = 0;
lands('the permission question is ignored for 30 s', await tap({ mic: 'ignored' }, async () => { mock.timers.tick(30_000); }), /Allow mic permission/);
F.allowLater(); await flush();
check('... allowed after that: the mic is switched off again', micsStopped === 1, micsStopped);
lands('room connect fails', await tap({ connect: new Error('refused') }), /Live voice isn't available/);
lands('... also when LiveKit reports it as a disconnect first', await tap({}, (room) => room.fire('Disconnected', 1)), /Live voice isn't available/);
lands('publishing the mic fails', await tap({ publish: new Error('x') }), /Couldn't start the mic/);
lands('no agent joins in 10 s', await tap({}, async () => { mock.timers.tick(10_000); }), /isn't running/);
window.isSecureContext = false;
lands('not https', await tap({}), /https/);
window.isSecureContext = true;
const real = V.ensureAudioElement;
V.ensureAudioElement = () => { throw new Error('unexpected'); };
lands('anything unexpected in the start', await tap({}), /Live voice isn't available/);
V.ensureAudioElement = real;

// ---- a running session that breaks
const ok = await tap({ agent: true });
check('a good start stays on LiveKit, listening', ok.engine === 'livekit' && ok.phase === 'listening' && ok.why === null, JSON.stringify(ok));
V.close();
lands('the agent leaves', await tap({ agent: true }, (room) => room.fire('ParticipantDisconnected', { identity: 'agent' })), /Voice stopped/);
lands("the agent's heartbeat stops", await tap({ agent: true }, async (room) => { data(room, { type: 'alive' }); mock.timers.tick(17_000); }), /Voice stopped/);
lands('the connection is lost', await tap({ agent: true }, (room) => room.fire('Disconnected', 1)), /Lost connection/);
for (const reason of ['stt_down', 'backend_down', 'llm_down', 'stt_limit', 'rate_limited', 'demo_limit']) {
  lands(`session_end ${reason}`, await tap({ agent: true }, (room) => data(room, { type: 'session_end', reason })), /Mic turned off/);
}

// ---- and what stays
for (const reason of ['idle', 'max_length']) {
  const r = await tap({ agent: true }, (room) => data(room, { type: 'session_end', reason }));
  check(`session_end ${reason}: a normal end, the mic stays`, r.engine === 'livekit' && r.phase === 'idle' && /Mic turned off/.test(r.notice ?? ''), JSON.stringify(r));
}
const expired = await tap({ token: 401 });
check('token 401: "log in again" on the mic (typing needs the login too)', expired.engine === 'livekit' && /login has expired/.test(expired.notice ?? ''), JSON.stringify(expired));
V.noteEcho('raw', 'test');
const echo = await tap({ connect: new Error('refused') });
check('echo mode (test only): the real error, no switch', echo.engine === 'livekit' && /LiveKit connect failed.*refused/.test(echo.notice ?? ''), JSON.stringify(echo));

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
