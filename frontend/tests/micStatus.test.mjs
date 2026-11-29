// The mic's status pill (src/voice/micStatus.ts): every state has words, and a failed mic tap says why
// (no https, mic blocked, voice server unreachable). Run from frontend/: npm test
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };

const M = await loadTs(join(src, 'voice', 'micStatus.ts'));
const { micStatusFor, startErrorMessage, MIC_MSG } = M;

// 1. The four states, each with text
check('idle shows nothing', micStatusFor('idle', 30) === null);
const rec = micStatusFor('recording', 24);
check('recording = listening', rec?.tone === 'listening');
check('recording says "Sun raha hoon..." with the seconds left', rec?.text === 'Sun raha hoon... 24s', rec?.text);
check('recording never shows negative seconds', micStatusFor('recording', -3)?.text === 'Sun raha hoon... 0s');
check('waiting = "Soch raha hoon..."', micStatusFor('waiting', 0)?.text === 'Soch raha hoon...' && micStatusFor('waiting', 0)?.tone === 'processing');
check('speaking = "Bol raha hoon..."', micStatusFor('speaking', 0)?.text === 'Bol raha hoon...' && micStatusFor('speaking', 0)?.tone === 'speaking');
check('starting has text too', !!micStatusFor('starting', 30)?.text);

// 2. Mic problems
const micErr = (kind) => Object.assign(new Error('x'), { kind });
check('plain http -> needs https', startErrorMessage(micErr('insecure'), null) === MIC_MSG.insecure);
check('https message mentions https', /https/i.test(MIC_MSG.insecure));
check('blocked mic -> "Mic ki permission do"', startErrorMessage(micErr('denied'), null).startsWith('Mic ki permission do'));
check('no mic found', startErrorMessage(micErr('noMic'), null) === MIC_MSG.noMic);
check('unknown mic error -> a message, not silence', startErrorMessage(new Error(''), null) === MIC_MSG.micFailed);
check('mic problem wins over a socket problem', startErrorMessage(micErr('denied'), new Error(MIC_MSG.connect)) === MIC_MSG.denied);

// 3. Voice server problems
check('server unreachable -> "voice server se connect nahi ho paya"',
  /voice server se connect nahi ho paya/i.test(startErrorMessage(null, new Error(MIC_MSG.connect))));
check('a socket error without text still says it could not connect', startErrorMessage(null, new Error('')) === MIC_MSG.connect);
check('a non-Error rejection -> connect message', startErrorMessage(null, 'boom') === MIC_MSG.connect);
check("the server's own refusal is kept", startErrorMessage(null, new Error('Your login has expired. Please log in again.')) === 'Your login has expired. Please log in again.');

// 4. Wiring: the recorder and the socket use these messages; the button shows the pill
const rec2 = readFileSync(join(src, 'voice', 'useVoiceRecorder.ts'), 'utf8');
check('recorder: insecure / denied / noMic kinds', ["'insecure'", "'denied'", "'noMic'"].every((k) => rec2.includes(`new MicPermissionError(${k})`)));
const sock = readFileSync(join(src, 'voice', 'voiceSocket.ts'), 'utf8');
check('socket: connect failures reject with MIC_MSG.connect', (sock.match(/MIC_MSG\.connect/g) || []).length >= 3);
check('socket: a connect timeout exists', /CONNECT_TIMEOUT_MS/.test(sock));
const btn = readFileSync(join(src, 'voice', 'MicButton.tsx'), 'utf8');
check('button: status pill rendered', btn.includes('<MicStatusPill'));
check('button: pill has dark-mode colours for every tone', (btn.match(/dark:bg-/g) || []).length >= 5);
check('button: start errors go through startErrorMessage', btn.includes('startErrorMessage(micErr, socketErr)'));

console.log(`\n${total - failed}/${total} passed`);
if (failed) process.exit(1);
