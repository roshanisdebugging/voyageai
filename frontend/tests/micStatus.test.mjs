// The live mic's status pill (src/voice/micStatus.ts): every state has words. Why a start failed is shown by the text
// input (liveKitFallback.test.mjs). Run from frontend/: npm test
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };

const M = await loadTs(join(src, 'voice', 'micStatus.ts'));
const { liveStatusFor, MIC_MSG } = M;

// 1. The states, each with text
check('idle shows nothing', liveStatusFor('idle') === null);
check('listening says so, and that the mic is on', liveStatusFor('listening')?.tone === 'listening' && liveStatusFor('listening')?.text === 'Mic on · Listening');
check('thinking', liveStatusFor('thinking')?.text === 'Mic on · Thinking...' && liveStatusFor('thinking')?.tone === 'processing');
check('speaking', liveStatusFor('speaking')?.text === 'Mic on · Speaking...' && liveStatusFor('speaking')?.tone === 'speaking');
check('connecting', liveStatusFor('connecting')?.text === 'Connecting...');
// English only (no Hinglish) in every mic message
const hinglish = /\b(hoon|raha|nahi|chahiye|karein|ki|mein|par|se|toot|jawab|dobara|daalein|yeh)\b/i;
check('no Hinglish in pill texts', ['connecting', 'listening', 'thinking', 'speaking', 'reconnecting'].every((p) => !hinglish.test(liveStatusFor(p).text)));
check('no Hinglish in error messages', Object.values(MIC_MSG).every((m) => !hinglish.test(m)), Object.values(MIC_MSG).find((m) => hinglish.test(m)));

// 2. The messages
check('https message mentions https', /https/i.test(MIC_MSG.insecure));
check('blocked mic -> "Allow mic permission"', MIC_MSG.denied.startsWith('Allow mic permission'));
check('server unreachable -> "Couldn\'t connect to the voice server"', /couldn't connect to the voice server/i.test(MIC_MSG.connect));

// 3. Wiring: the button shows the pill
const btn = readFileSync(join(src, 'voice', 'MicButton.tsx'), 'utf8');
check('button: status pill rendered', btn.includes('<MicStatusPill'));
check('button: pill has dark-mode colours for every tone', (btn.match(/dark:bg-/g) || []).length >= 5);

console.log(`\n${total - failed}/${total} passed`);
if (failed) process.exit(1);
