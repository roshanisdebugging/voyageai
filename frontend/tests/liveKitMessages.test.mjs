// LiveKit voice engine (src/voice/livekit/liveKitMessages.ts, voiceEngine.ts, micStatus.ts liveStatusFor):
// the flag, the agent's messages -> /ws/voice's message types, the listening / thinking / speaking tracker.
// Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };
const J = (v) => JSON.stringify(v);

const E = await loadTs(join(src, 'voice', 'voiceEngine.ts'));
const M = await loadTs(join(src, 'voice', 'livekit', 'liveKitMessages.ts'));
const S = await loadTs(join(src, 'voice', 'micStatus.ts'));
const { resolveVoiceEngine, VOICE_ENGINE, VOICE_ENGINE_KEY } = E;
const { mapAgentMessage, PhaseTracker, roundLocation, contextMessage, sessionEndText, STUCK_MS } = M;

// 1. The flag
check('default is websocket', resolveVoiceEngine(undefined, null) === 'websocket');
check('VITE_VOICE_ENGINE=livekit turns it on', resolveVoiceEngine('livekit', null) === 'livekit');
check('the browser override wins (livekit over env websocket)', resolveVoiceEngine('websocket', 'livekit') === 'livekit');
check('the browser override wins (websocket over env livekit)', resolveVoiceEngine('livekit', 'websocket') === 'websocket');
check('unknown values mean websocket', resolveVoiceEngine('LiveKit', 'yes') === 'websocket' && resolveVoiceEngine(1, {}) === 'websocket');
check('no window / env in node: websocket', VOICE_ENGINE === 'websocket');
check('override key name', VOICE_ENGINE_KEY === 'cruiser_voice_engine');

// 2. transcript -> transcript (+ heard)
const tr = (sarvam) => mapAgentMessage('transcript', { type: 'transcript', id: 'utt-001', results: { sarvam } });
let ev = tr({ text: ' Jaipur ka plan dikhao ', language: 'hi-IN', error: null });
check('transcript -> server transcript', ev[0].kind === 'server' && ev[0].msg.type === 'transcript' && ev[0].msg.turn_id === 'utt-001'
  && ev[0].msg.text === 'Jaipur ka plan dikhao' && ev[0].msg.language === 'hi-IN', J(ev));
check('transcript -> heard (the "Heard:" line, thinking)', ev[1]?.kind === 'heard' && ev[1].text === 'Jaipur ka plan dikhao', J(ev));
check('STT error: no heard', tr({ text: 'x', error: 'http_500' }).every((e) => e.kind !== 'heard'));
check('echo of the hint: no heard', tr({ text: 'x', echo: true }).every((e) => e.kind !== 'heard'));
check('empty text: no heard', tr({ text: '  ' }).every((e) => e.kind !== 'heard'));
check('transcript on the wrong topic is ignored', mapAgentMessage('reply', { type: 'transcript', id: 'u', results: {} }).length === 0);

// 3. reply_meta -> the same "reply" as /ws/voice (audio on the track)
const meta = { type: 'reply_meta', id: 'utt-002', reply_text: 'Jaipur ka plan khol diya.', action: 'open_trip',
  ui_actions: [{ type: 'open_trip', trip_id: 't1' }, { type: 'navigate', to: '/trip' }], note: 'Details badal sakti hain.',
  note_attribution: 'Google Maps', pending_confirmation: { id: 'p1', summary: 'Add ₹500 expense?', title: 'Add this expense?' },
  llm_ms: 900, tool_ms: 10, error_code: undefined };
ev = mapAgentMessage('reply', meta);
const r = ev[0].msg;
check('reply_meta -> server reply', ev[0].kind === 'server' && r.type === 'reply' && r.turn_id === 'utt-002');
check('reply keeps ui_actions / note / attribution / pending_confirmation / action',
  J(r.ui_actions) === J(meta.ui_actions) && r.note === meta.note && r.note_attribution === 'Google Maps'
  && J(r.pending_confirmation) === J(meta.pending_confirmation) && r.action === 'open_trip', J(r));
check('reply has no base64 audio (it plays from the LiveKit track)', r.reply_audio_base64 === null);
check('reply -> replied (speaks)', ev[1].kind === 'replied' && J(ev[1].ids) === '["utt-002"]' && ev[1].speaks === true, J(ev[1]));
ev = mapAgentMessage('reply', { type: 'reply_meta', id: 'utt-004', ids: ['utt-003', 'utt-004'], reply_text: '' });
check('split utterance: replied for every piece; empty reply does not speak', J(ev[1].ids) === '["utt-003","utt-004"]' && ev[1].speaks === false);

// 4. audio / skipped / errors
check('reply_audio ok -> audio_start', J(mapAgentMessage('reply', { type: 'reply_audio', id: 'u1', tts_ms: 600, tts_error: null })) === J([{ kind: 'audio_start', id: 'u1' }]));
ev = mapAgentMessage('reply', { type: 'reply_audio', id: 'u1', tts_ms: 0, tts_error: 'sarvam: http_429 x' });
check('TTS failure -> tts_failed event (no error toast) + audio_end', J(ev) === J([{ kind: 'tts_failed', id: 'u1' }, { kind: 'audio_end', id: 'u1' }]), J(ev));
check('TTS disabled is not a failure', J(mapAgentMessage('reply', { type: 'reply_audio', id: 'u1', tts_error: 'tts_disabled' })) === J([{ kind: 'audio_end', id: 'u1' }]));
check('reply_audio_done -> audio_end', J(mapAgentMessage('reply', { type: 'reply_audio_done', id: 'u1' })) === J([{ kind: 'audio_end', id: 'u1' }]));
check('turn_skipped -> turn_end', J(mapAgentMessage('reply', { type: 'turn_skipped', id: 'u9' })) === J([{ kind: 'turn_end', id: 'u9' }]));
ev = mapAgentMessage('reply', { type: 'error', id: 'u5', stage: 'brain', code: 'rate_limited', message: 'Too many voice requests. Try again in a minute.' });
check('brain error -> error with the backend message + turn_end', ev[0].msg.type === 'error' && ev[0].msg.code === 'rate_limited'
  && ev[0].msg.message.startsWith('Too many') && ev[1].kind === 'turn_end', J(ev));
ev = mapAgentMessage('reply', { type: 'error', id: 'u6', stage: 'brain', code: 'timeout' });
check('brain error without a message gets a plain one', ev[0].msg.message === 'Something went wrong. Please try again.');

// 5. voice_control
ev = mapAgentMessage('voice_control', { type: 'confirm_result', pending_id: 'p1', ok: true, reply_text: 'Expense add ho gaya.', ui_actions: [{ type: 'refresh', what: 'expenses' }], request_id: 'r1' });
check('confirm_result -> the same shape as /ws/voice', J(ev[0].msg) === J({ type: 'confirm_result', pending_id: 'p1', ok: true, reply_text: 'Expense add ho gaya.', ui_actions: [{ type: 'refresh', what: 'expenses' }] }), J(ev));
check('confirm_result: ok only when exactly true', mapAgentMessage('voice_control', { type: 'confirm_result', ok: 'yes' })[0].msg.ok === false);
check('session_end -> session_end', J(mapAgentMessage('voice_control', { type: 'session_end', reason: 'idle' })) === J([{ kind: 'session_end', reason: 'idle' }]));
check('session_end texts', sessionEndText('idle').includes('2 minutes') && sessionEndText('max_length').includes('10-minute') && sessionEndText('x') === 'The voice session ended.');
check('confirm_result on the reply topic is ignored', mapAgentMessage('reply', { type: 'confirm_result', ok: true }).length === 0);
check('unknown topic / type / junk ignored', mapAgentMessage('other', { type: 'reply_meta', id: 'x' }).length === 0
  && mapAgentMessage('reply', { type: 'whatever', id: 'x' }).length === 0 && mapAgentMessage('reply', null).length === 0
  && mapAgentMessage(undefined, {}).length === 0);

// 6. listening / thinking / speaking
const t = new PhaseTracker();
const apply = (topic, msg, now) => mapAgentMessage(topic, msg).forEach((e) => t.apply(e, now));
check('starts listening', t.phase() === 'listening' && !t.busy());
apply('transcript', { type: 'transcript', id: 'utt-001', results: { sarvam: { text: 'hospital batao' } } }, 0);
check('heard -> thinking', t.phase() === 'thinking');
apply('reply', { type: 'reply_meta', id: 'utt-001', reply_text: 'Paas mein do hospital hain.' }, 100);
check('reply came, audio not yet -> still thinking', t.phase() === 'thinking');
apply('reply', { type: 'reply_audio', id: 'utt-001', tts_error: null }, 200);
check('audio started -> speaking', t.phase() === 'speaking');
apply('reply', { type: 'reply_audio_done', id: 'utt-001' }, 300);
check('played out -> listening', t.phase() === 'listening' && !t.busy());
// step 7: a barge-in cut (extra fields) is the same audio_end; a dropped reply (no reply_audio) also ends
check('reply_audio_done interrupted -> the same audio_end', J(mapAgentMessage('reply', { type: 'reply_audio_done', id: 'utt-009', interrupted: true, played_ms: 1200, total_ms: null })) === J([{ kind: 'audio_end', id: 'utt-009' }]));
{
  const t2 = new PhaseTracker();
  const ap = (topic, msg, now) => mapAgentMessage(topic, msg).forEach((e) => t2.apply(e, now));
  ap('transcript', { type: 'transcript', id: 'utt-a', results: { sarvam: { text: 'mausam batao' } } }, 0);
  ap('reply', { type: 'reply_meta', id: 'utt-a', reply_text: 'Aaj dhoop hai.' }, 100);
  ap('reply', { type: 'reply_audio', id: 'utt-a', tts_error: null }, 200);
  ap('transcript', { type: 'transcript', id: 'utt-b', results: { sarvam: { text: 'aur kal?' } } }, 250);
  ap('reply', { type: 'reply_meta', id: 'utt-b', reply_text: 'Kal baarish.' }, 260);
  check('two replies, one speaking', t2.phase() === 'speaking');
  ap('reply', { type: 'reply_audio_done', id: 'utt-a', interrupted: true, played_ms: 900, total_ms: 2400 }, 300);
  ap('reply', { type: 'reply_audio_done', id: 'utt-b', interrupted: true, played_ms: 0, total_ms: null }, 301);
  check('interrupted (cut + dropped before its audio) -> listening, not busy', t2.phase() === 'listening' && !t2.busy(), t2.phase());
}
apply('transcript', { type: 'transcript', id: 'utt-002', results: { sarvam: { text: 'umm' } } }, 400);
apply('reply', { type: 'turn_skipped', id: 'utt-002' }, 500);
check('skipped turn -> listening', t.phase() === 'listening');
apply('transcript', { type: 'transcript', id: 'utt-003', results: { sarvam: { text: 'part one' } } }, 600);
apply('transcript', { type: 'transcript', id: 'utt-004', results: { sarvam: { text: 'part two' } } }, 700);
apply('reply', { type: 'reply_meta', id: 'utt-004', ids: ['utt-003', 'utt-004'], reply_text: '' }, 800);
check('split utterance answered once (empty reply, nothing to speak) -> listening', t.phase() === 'listening', t.phase());
apply('transcript', { type: 'transcript', id: 'utt-005', results: { sarvam: { text: 'x' } } }, 1000);
apply('reply', { type: 'error', id: 'utt-005', stage: 'brain', code: 'timeout' }, 1100);
check('brain error -> listening', t.phase() === 'listening');
apply('transcript', { type: 'transcript', id: 'utt-006', results: { sarvam: { text: 'x' } } }, 2000);
apply('reply', { type: 'reply_meta', id: 'utt-006', reply_text: 'Theek hai.' }, 2100);
apply('reply', { type: 'reply_audio', id: 'utt-006', tts_error: 'sarvam: http_500' }, 2200);
check('TTS failed -> listening (no stuck "speaking")', t.phase() === 'listening');
apply('transcript', { type: 'transcript', id: 'utt-007', results: { sarvam: { text: 'x' } } }, 3000);
t.sweep(3000 + STUCK_MS - 1);
check('a lost reply still shows thinking before the limit', t.phase() === 'thinking');
t.sweep(3000 + STUCK_MS + 1);
check('a lost reply stops counting after STUCK_MS', t.phase() === 'listening');

// 7. context
check('roundLocation as /ws/voice start', J(roundLocation({ lat: 26.9239451, lng: 75.8267237, accuracy_m: 18.6 })) === J({ lat: 26.92395, lng: 75.82672, accuracy_m: 19 }));
check('roundLocation: missing / NaN -> null', roundLocation(null) === null && roundLocation({ lat: NaN, lng: 1, accuracy_m: 5 }) === null);
const cm = JSON.parse(contextMessage({ screen: '/trip', trip_id: 't1', location: null, screen_place: null, voice_language: 'auto' }));
check('voice_context message', cm.type === 'voice_context' && cm.trip_id === 't1' && cm.screen === '/trip' && cm.location === null);
check('voice_context is well under the agent\'s 2 KB cap', contextMessage({ screen: '/details/' + 'a'.repeat(190), trip_id: 't'.repeat(80),
  location: { lat: 1, lng: 2, accuracy_m: 3 }, screen_place: { place_id: 'p'.repeat(300), name: 'n'.repeat(120), address: 'a'.repeat(200) }, voice_language: 'auto' }).length < 2048);

// 8. the pill
check('live pill: connecting', S.liveStatusFor('connecting')?.text === 'Connecting...');
check('live pill says the mic is on in every session state', ['listening', 'thinking', 'speaking', 'reconnecting'].every((p) => S.liveStatusFor(p)?.text.startsWith('Mic on')));
check('live pill: idle shows nothing', S.liveStatusFor('idle') === null);
check('push-to-talk pill unchanged', S.micStatusFor('recording', 24)?.text === 'Listening... 24s' && S.micStatusFor('waiting', 0)?.text === 'Thinking...');

// Step 9, item 4: failure behaviour (the page rows)
{
  const { TtsFallback, TTS_NOTICE_TEXT, SESSION_END_INFO, AGENT_GONE_TEXT, AGENT_MISSING_TEXT, TAP_TO_TALK_LABEL } = M;
  // TTS down: each failed reply's text is shown; one notice after 2 in a row; never again in the session.
  const fb = new TtsFallback();
  const run = (id, text, audio, f = fb) => {
    const out = [];
    for (const e of [...mapAgentMessage('reply', { type: 'reply_meta', id, reply_text: text, ui_actions: [] }),
      ...mapAgentMessage('reply', { type: 'reply_audio', id, tts_error: audio })]) {
      const r = f.apply(e);
      if (r) out.push(r);
    }
    return out;
  };
  check('TTS down 1st: the reply text shown, no notice', J(run('a', 'Jaipur mein 3 din.', 'sarvam: http_500')) === J([{ show: 'Jaipur mein 3 din.', notice: null }]));
  check('TTS down 2nd in a row: text + the notice', J(run('b', 'Hawa Mahal paas hai.', 'timeout')) === J([{ show: 'Hawa Mahal paas hai.', notice: TTS_NOTICE_TEXT }]));
  check('notice text', TTS_NOTICE_TEXT === 'Voice replies unavailable, showing text');
  check('3rd: text only (the notice is shown once a session)', J(run('c', 'Theek hai.', 'timeout')) === J([{ show: 'Theek hai.', notice: null }]));
  check('a reply that plays: nothing shown', J(run('d', 'Ho gaya.', null)) === '[]');
  check('TTS off / empty text is not a failure', J(run('e', 'x', 'tts_disabled')) === '[]');
  fb.reset();
  run('f', 'one', 'timeout');
  check('reset (new session): the notice can show again', J(run('g', 'two', 'timeout')) === J([{ show: 'two', notice: TTS_NOTICE_TEXT }]));
  const f2 = new TtsFallback();
  const n = (id, a) => run(id, id, a, f2).map((r) => r.notice);
  check('a reply that plays between failures resets the count',
    J([n('p', 'timeout'), n('q', null), n('r', 'timeout'), n('s', 'timeout')]) === J([[null], [], [null], [TTS_NOTICE_TEXT]]));
  // STT down / backend down / LLM down / STT limit: the session_end reasons, shown as errors.
  for (const reason of ['stt_down', 'backend_down', 'llm_down', 'stt_limit']) {
    const t = sessionEndText(reason);
    check(`session_end ${reason}: its own text, an error`, t.startsWith('Mic turned off') && t !== sessionEndText('x') && !SESSION_END_INFO.has(reason), t);
  }
  check('idle / max_length stay info', SESSION_END_INFO.has('idle') && SESSION_END_INFO.has('max_length'));
  check('agent gone without session_end (crash) text', AGENT_GONE_TEXT === 'Voice stopped. Tap to try again.');
  check('agent not running: notice + "Use tap-to-talk"', AGENT_MISSING_TEXT.includes("isn't running") && TAP_TO_TALK_LABEL === 'Use tap-to-talk');
  // "Use tap-to-talk": switches the engine for this page load (memory only) and tells MicButton (it remounts).
  let calls = 0;
  const off = E.subscribeVoiceEngine(() => { calls++; });
  check('engine before: pending (null) until loadVoiceEngine answers (step 10)', E.currentVoiceEngine() === null);
  E.switchToTapToTalk();
  E.switchToTapToTalk();
  check('after Use tap-to-talk: websocket, listeners told once', E.currentVoiceEngine() === 'websocket' && calls === 1, calls);
  off();
}

// Test 2 fix: the agent's heartbeat; a dead agent ends the session instead of "Listening" forever
{
  const { AgentWatch, AGENT_SILENT_MS } = M;
  check('alive -> alive event (voice_control only)', J(mapAgentMessage('voice_control', { type: 'alive' })) === J([{ kind: 'alive' }])
    && J(mapAgentMessage('reply', { type: 'alive' })) === '[]');
  const w = new AgentWatch();
  w.reset(0);
  check('not armed before the first heartbeat (an older agent is never judged)', !w.gone(60_000, false));
  w.heard(1_000, true);
  check('armed: quiet up to 15 s is fine', !w.gone(1_000 + AGENT_SILENT_MS, false) && AGENT_SILENT_MS === 15_000);
  check('quiet over 15 s: gone', w.gone(1_000 + AGENT_SILENT_MS + 1, false));
  check('never while we are reconnecting', !w.gone(100_000, true));
  w.resumed(100_000);
  check('after our reconnect: a full window again', !w.gone(100_000 + AGENT_SILENT_MS, false) && w.gone(100_000 + AGENT_SILENT_MS + 1, false));
  w.heard(200_000, false);
  check('any agent message counts as a sign of life', !w.gone(200_000 + AGENT_SILENT_MS, false));
  w.reset(300_000);
  check('a new session: disarmed again', !w.gone(900_000, false));
}


// 9. Echo mode (backend/livekit_voice/echo_session.py)
{
  let e = mapAgentMessage('voice_control', { type: 'agent_mode', echo: 'transcript', sample_rate: 48000 });
  check('agent_mode -> echo mode', e.length === 1 && e[0].kind === 'agent_mode' && e[0].echo === 'transcript', J(e));
  e = mapAgentMessage('voice_control', { type: 'agent_mode', echo: null });
  check('agent_mode without echo -> null', e[0]?.echo === null, J(e));
  check('agent_mode on the wrong topic is ignored', mapAgentMessage('reply', { type: 'agent_mode', echo: 'raw' }).length === 0);
  e = mapAgentMessage('voice_control', { type: 'alive', echo: 'raw' });
  check('alive carries the echo mode', e[0]?.kind === 'alive' && e[0].echo === 'raw', J(e));
  e = mapAgentMessage('voice_control', { type: 'alive' });
  check('alive without echo has no echo key', e[0]?.kind === 'alive' && !('echo' in e[0]), J(e));
  e = mapAgentMessage('reply', { type: 'echo_reply', id: 'utt-003', mode: 'transcript', text: 'hello there' });
  check('echo_reply -> replied (speaks)', e[0]?.kind === 'replied' && e[0].ids[0] === 'utt-003' && e[0].speaks && e[0].text === 'hello there', J(e));
  e = mapAgentMessage('reply', { type: 'echo_reply', id: 'utt-004', text: '  ' });
  check('empty echo_reply does not speak', e[0]?.kind === 'replied' && !e[0].speaks, J(e));
  check('echo_reply without id is ignored', mapAgentMessage('reply', { type: 'echo_reply', text: 'x' }).length === 0);
  check('echo_timing spoken: nothing (audio_done ends it)', mapAgentMessage('reply', { type: 'echo_timing', id: 'u', outcome: 'spoken' }).length === 0);
  e = mapAgentMessage('reply', { type: 'echo_timing', id: 'utt-005', outcome: 'empty_transcript' });
  check('echo_timing not spoken -> turn_end + audio_end', e.length === 2 && e[0].kind === 'turn_end' && e[1].kind === 'audio_end' && e[1].id === 'utt-005', J(e));
  check('echo_timing on the wrong topic is ignored', mapAgentMessage('transcript', { type: 'echo_timing', id: 'u', outcome: 'stt_error' }).length === 0);
}
console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
