// The voice language selector (src/voice/voiceLanguage.ts): the value, its persistence across reloads, and that it is
// sent with every voice turn and Confirm / Cancel tap (src/voice/textVoice.ts). Run from frontend/: npm test
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };

// A browser-like window: localStorage that survives "reloads" (a new module instance reading the same store).
class Store {
  constructor() { this.data = new Map(); }
  getItem(k) { return this.data.has(k) ? this.data.get(k) : null; }
  setItem(k, v) { this.data.set(k, String(v)); }
  removeItem(k) { this.data.delete(k); }
  clear() { this.data.clear(); }
}
const store = new Store();
const events = [];
globalThis.window = { localStorage: store, dispatchEvent: (e) => events.push(e), addEventListener() {}, removeEventListener() {} };
globalThis.CustomEvent = class { constructor(type, init) { this.type = type; this.detail = init?.detail; } };

const V = await loadTs(join(src, 'voice', 'voiceLanguage.ts'));

check('options: Auto, हिन्दी, English, বাংলা (in that order)', JSON.stringify(V.VOICE_LANGUAGES.map(o => [o.id, o.label]))
  === JSON.stringify([['auto', 'Auto'], ['hi', 'हिन्दी'], ['en', 'English'], ['bn', 'বাংলা']]));
check('mic chip labels: Auto / हि / EN / বা', V.VOICE_LANGUAGES.map(o => o.short).join(' / ') === 'Auto / हि / EN / বা');
check('default: auto', V.getVoiceLanguage() === 'auto');
for (const [raw, want] of [['hi', 'hi'], ['en', 'en'], ['bn', 'bn'], ['auto', 'auto'], ['fr', 'auto'], ['', 'auto'], [null, 'auto'], [7, 'auto'], ['HI', 'auto']]) {
  check(`sanitize ${JSON.stringify(raw)} -> ${want}`, V.sanitizeVoiceLanguage(raw) === want);
}
check('set hi: stored under cruiser_voice_language', V.setVoiceLanguage('hi') === 'hi' && store.getItem('cruiser_voice_language') === 'hi');
check('set hi: a change event for the other selector', events.at(-1)?.type === V.VOICE_LANGUAGE_CHANGED && events.at(-1)?.detail === 'hi');
check('read back: hi', V.getVoiceLanguage() === 'hi');
check('a tampered stored value reads as auto', (store.setItem('cruiser_voice_language', 'klingon'), V.getVoiceLanguage() === 'auto'));
V.setVoiceLanguage('en');
check('mic control cycles Auto -> हि -> EN -> বা -> Auto', V.nextVoiceLanguage('auto') === 'hi' && V.nextVoiceLanguage('hi') === 'en'
  && V.nextVoiceLanguage('en') === 'bn' && V.nextVoiceLanguage('bn') === 'auto');
const broken = { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); } };
check('blocked storage: the choice still works for this page (memory)', V.setVoiceLanguage('hi', broken) === 'hi'
  && V.getVoiceLanguage(broken) === 'hi');
V.setVoiceLanguage('en');

// main.tsx wipes localStorage on every load except a keep-list: the voice language must be on it.
const mainSrc = readFileSync(join(src, 'main.tsx'), 'utf8');
check('main.tsx keeps the voice language through its storage wipe', /for \(const key of \[[^\]]*VOICE_LANGUAGE_KEY/.test(mainSrc));
// a "reload": the wipe keeps the key, a new module instance reads it
const kept = store.getItem('cruiser_voice_language');
store.clear();
store.setItem('cruiser_voice_language', kept);
const V2 = await loadTs(join(src, 'voice', 'voiceLanguage.ts'));
check('after a reload: still English', V2.getVoiceLanguage() === 'en', V2.getVoiceLanguage());

// textVoice sends it: turn, confirm and cancel carry `voice_language`, read at the time of the call.
const S = await loadTs(join(src, 'voice', 'textVoice.ts'), {
  '../config/apiConfig': 'export const getApiBaseUrl = () => "http://test"; export const getAuthHeaders = () => ({}); export const getDefaultFetchOptions = () => ({});',
});
const sent = [];
globalThis.fetch = async (url, init) => {
  sent.push({ path: url.split('/').pop(), ...JSON.parse(init.body) });
  return { ok: true, status: 200, json: async () => ({ ok: true, reply: { reply_text: 'ok' }, result: { ok: true } }) };
};
const turn = async () => {
  S.textVoice.send('conv1', 'hello', { screen: '/home', trip_id: null, location: null, screen_place: null });
  await new Promise((r) => setTimeout(r, 0));   // one at a time: let it finish
};
await turn();
check('a turn carries language "en"', sent.at(-1)?.path === 'turn' && sent.at(-1)?.voice_language === 'en', JSON.stringify(sent.at(-1)));
store.setItem('cruiser_voice_language', 'hi');
await turn();
check('a change applies from the next turn: it carries "hi"', sent.at(-1)?.voice_language === 'hi', JSON.stringify(sent.at(-1)));
S.textVoice.confirm('conv1', 'p1', null);
S.textVoice.cancel('conv1', 'p1');
check('confirm and cancel carry it too', sent.at(-2)?.kind === 'confirm' && sent.at(-2)?.voice_language === 'hi'
  && sent.at(-1)?.kind === 'cancel' && sent.at(-1)?.voice_language === 'hi');
store.setItem('cruiser_voice_language', 'bn');
await turn();
check('Bengali: the turn carries "bn"', sent.at(-1)?.voice_language === 'bn', JSON.stringify(sent.at(-1)));
store.setItem('cruiser_voice_language', 'auto');
await turn();
check('auto is sent as "auto" (the server detects the language)', sent.at(-1)?.voice_language === 'auto');

// ---- the framework: beta languages that only the LiveKit voice offers (none ship yet; tested with a made-up one) ----
const beta = [{ id: 'zz', label: 'ZZ', short: 'Z', spoken: 'Zed (beta)', beta: true }];
const EIGHT = ['ta', 'ml', 'te', 'kn', 'mr', 'gu', 'pa', 'od'];
const BASE = ['auto', 'hi', 'en', 'bn'];
const ids = list => JSON.stringify(list.map(o => o.id));
check('the default beta list is exactly the eight', V.DEFAULT_BETA_LANGUAGES === EIGHT.join(',')
  && ids(V.LIVEKIT_BETA_LANGUAGES) === JSON.stringify(EIGHT) && ids(V.enabledBeta(undefined)) === JSON.stringify(EIGHT));
check('every one of them is marked beta', V.LIVEKIT_BETA_LANGUAGES.every(o => o.beta === true && o.spoken.endsWith('(beta)')));
check('an env value replaces the list', ids(V.enabledBeta('ta, MR')) === '["ta","mr"]' && V.enabledBeta('zz').length === 0);
check('an empty env value turns them all off', V.enabledBeta('').length === 0 && V.enabledBeta('  ').length === 0);
check('hi / en / bn and Auto are the same four entries', ids(V.VOICE_LANGUAGES) === JSON.stringify(BASE));
check('LiveKit lists the base four, then the eight', ids(V.voiceLanguagesFor('livekit')) === JSON.stringify([...BASE, ...EIGHT]));
check('the text input (and a pending engine) never lists any of the eight',
  ids(V.voiceLanguagesFor('text')) === JSON.stringify(BASE) && ids(V.voiceLanguagesFor(null)) === JSON.stringify(BASE));
for (const code of EIGHT) {
  store.setItem('cruiser_voice_language', code);
  check(`${code}: kept on LiveKit, read as "auto" on the text input`, V.getVoiceLanguage(store, 'livekit') === code
    && V.getVoiceLanguage(store, 'text') === 'auto');
  const from = sent.length;
  await turn();
  S.textVoice.confirm('conv1', 'p1');
  S.textVoice.cancel('conv1', 'p1');
  check(`${code}: never sent by the text input (turn, confirm, cancel)`, sent.length === from + 3 && sent.slice(from).every(m => m.voice_language === 'auto'),
    JSON.stringify(sent.slice(from).map(m => m.voice_language)));
}
check('the text input never lists a beta language', V.voiceLanguagesFor('text', beta).every(o => o.id !== 'zz')
  && V.voiceLanguagesFor('text', beta).length === 4 && V.voiceLanguagesFor(null, beta).length === 4);
check('LiveKit lists the base four, then the beta one, flagged beta', JSON.stringify(V.voiceLanguagesFor('livekit', beta).map(o => o.id))
  === JSON.stringify(['auto', 'hi', 'en', 'bn', 'zz']) && V.voiceLanguagesFor('livekit', beta).at(-1).beta === true);
check('LiveKit with the list switched off shows exactly the four (as before)', V.voiceLanguagesFor('livekit', V.enabledBeta('')).length === 4);
check('a stored beta id is kept only when it is a known beta language', V.sanitizeVoiceLanguage('zz', beta) === 'zz'
  && V.sanitizeVoiceLanguage('zz') === 'auto' && V.sanitizeVoiceLanguage('qq', beta) === 'auto');
store.setItem('cruiser_voice_language', 'zz');
check('on LiveKit a stored beta language is returned', V.getVoiceLanguage(store, 'livekit', beta) === 'zz');
check('on the text input the same stored value reads as "auto" (it is never sent)',
  V.getVoiceLanguage(store, 'text', beta) === 'auto' && V.getVoiceLanguage(store, null, beta) === 'auto');
check('the mic chip cycles through the beta language too, then back to Auto',
  V.nextVoiceLanguage('bn', V.voiceLanguagesFor('livekit', beta)) === 'zz' && V.nextVoiceLanguage('zz', V.voiceLanguagesFor('livekit', beta)) === 'auto');
check('...and on the text input the chip still goes bn -> auto', V.nextVoiceLanguage('bn', V.voiceLanguagesFor('text', beta)) === 'auto');
store.setItem('cruiser_voice_language', 'auto');

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
