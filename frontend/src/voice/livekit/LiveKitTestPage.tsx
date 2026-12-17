/**
 * DEV ONLY: /dev/livekit-test (not linked in the app, not in production builds). The LiveKit voice TRANSPORT test
 * page, for echo mode (backend VOICE_ECHO_MODE=1, ECHO_MODE raw / fixed / transcript; see docs/ECHO_TESTING.md).
 *
 * It drives the same session code as the app's mic (liveKitVoice.ts), so what is tested here is what the app runs,
 * and shows its diagnostics: devices (switched with room.switchActiveDevice), the capture constraints and what the
 * browser applied, the publish options, both level meters, the agent's VAD state, WebRTC stats every 2 s, playback
 * blocked, "Speak test line", and the last 20 utterances with their timings (from the end of speech).
 *
 * Token: ?url=...&token=... (printed by backend/livekit_voice/dev_token.py) joins with no backend at all; else
 * POST /api/voice/token (log in first). Settings by URL: ?ec= ?ns= ?agc= ?dtx= ?red= ?preset= (audioSettings.ts).
 * The old page (trip picker, reply_meta, ui_actions, the OpenAI column) is LiveKitBrainTestPage.tsx at
 * /dev/livekit-brain-test.
 */
import React, { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { inboundVerdict, lossPercent, PRESET_BITRATE, type PresetName } from './audioSettings';
import { liveKitVoice } from './liveKitVoice';

const TAP_LEVEL = 0.02;   // remote meter above this after "Speak test line" = the reply is audible

const Meter: React.FC<{ label: string; level: number; note?: string }> = ({ label, level, note }) => (
  <div className="flex items-center gap-2 text-xs">
    <span className="w-24 shrink-0">{label}</span>
    <div className="h-3 flex-1 overflow-hidden rounded-full bg-gray-300">
      <div className="h-full bg-[#355F58] transition-[width] duration-75" style={{ width: `${Math.min(100, level * 300)}%` }} />
    </div>
    <span className="w-24 shrink-0 tabular-nums opacity-70">{note ?? level.toFixed(3)}</span>
  </div>
);

const fmt = (v: number | null | undefined, unit = '', digits = 0) => (v === null || v === undefined ? '—' : `${v.toFixed(digits)}${unit}`);

const LiveKitTestPage: React.FC = () => {
  const state = useSyncExternalStore(liveKitVoice.subscribe, liveKitVoice.getState);
  const d = useSyncExternalStore(liveKitVoice.subscribeDiag, liveKitVoice.getDiag);
  const [levels, setLevels] = useState({ local: 0, remote: 0, hasLocal: false, hasRemote: false });
  const [tapResult, setTapResult] = useState<string | null>(null);
  const tapAt = useRef<number | null>(null);
  const [devToken] = useState(() => {
    const q = new URLSearchParams(window.location.search);
    const url = q.get('url');
    const token = q.get('token');
    return url && token ? { url, token } : null;
  });
  const logRef = useRef<HTMLPreElement | null>(null);
  const live = state.phase !== 'idle' && state.phase !== 'connecting';

  useEffect(() => {
    liveKitVoice.useDevToken(devToken);
    return () => { liveKitVoice.useDevToken(null); liveKitVoice.close(); };
  }, [devToken]);

  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight;
  }, [d.events]);

  // The meters: made again when the session goes live and whenever the mic device / constraints change (a switch
  // replaces the mic's MediaStreamTrack; the old analyser would keep reading the old one).
  useEffect(() => {
    if (!live) return;
    let alive = true;
    let cleanup = () => {};
    let timer: number | undefined;
    void liveKitVoice.meters().then((m) => {
      if (!alive) { m.cleanup(); return; }
      cleanup = m.cleanup;
      timer = window.setInterval(() => {
        const local = m.local?.() ?? 0;
        const remote = m.remote?.() ?? 0;
        setLevels({ local, remote, hasLocal: !!m.local, hasRemote: !!m.remote });
        if (tapAt.current !== null && remote > TAP_LEVEL) {
          setTapResult(`tap -> first audible agent audio: ${Math.round(performance.now() - tapAt.current)} ms (page meter, ±50 ms)`);
          tapAt.current = null;
        }
      }, 50);
    });
    return () => { alive = false; if (timer) window.clearInterval(timer); cleanup(); };
  }, [live, d.activeInput, d.applied]);

  const speakTest = () => {
    if (liveKitVoice.speakTestLine()) {
      tapAt.current = performance.now();
      setTapResult('waiting for the agent audio…');
    }
  };

  const s = d.settings;
  const inbound = d.inbound;
  const verdict = inboundVerdict(inbound);
  const inLoss = inbound ? lossPercent(inbound.packetsReceived, inbound.packetsLost) : null;
  const outLoss = d.outbound ? lossPercent(d.outbound.packetsSent, d.outbound.remoteLost) : null;
  const echo = state.echo ?? (typeof d.agentMode?.echo === 'string' ? d.agentMode.echo : null);

  return (
    <div className="mx-auto max-w-3xl p-4 font-sans text-sm text-[#1F2522]">
      <div className="mb-3 flex flex-wrap items-center gap-3">
        <h1 className="text-xl font-semibold">LiveKit transport test</h1>
        {echo && <span className="rounded-md bg-red-600 px-2 py-1 text-xs font-extrabold uppercase tracking-wider text-white">Echo mode · {echo}</span>}
        <span className="text-xs opacity-70">token: {devToken ? 'dev_token.py (no backend)' : '/api/voice/token (login)'}</span>
      </div>

      <div className="mb-3 flex flex-wrap items-center gap-2">
        <button type="button" onClick={() => liveKitVoice.toggle()} disabled={state.phase === 'connecting'}
          className="rounded-lg bg-[#355F58] px-5 py-2.5 text-white disabled:opacity-60">
          {state.phase === 'idle' ? 'Start session' : state.phase === 'connecting' ? 'Connecting…' : 'Stop session'}
        </button>
        <button type="button" onClick={speakTest} disabled={!live}
          className="rounded-lg border border-[#355F58] px-4 py-2.5 text-[#355F58] disabled:opacity-40">
          Speak test line
        </button>
        {d.playbackBlocked && (
          <button type="button" onClick={() => void liveKitVoice.unlockPlayback()}
            className="rounded-lg bg-amber-500 px-4 py-2.5 font-semibold text-white">
            Audio blocked: Unlock audio
          </button>
        )}
        <span className="text-xs">phase <b>{state.phase}</b> · VAD <b>{d.vad}</b> · quality you <b>{d.quality.local}</b> / agent <b>{d.quality.agent}</b></span>
      </div>
      {state.notice && <div className={`mb-3 rounded p-2 text-xs ${state.notice.tone === 'error' ? 'bg-red-100 text-red-800' : 'bg-gray-100'}`}>{state.notice.text}</div>}
      {tapResult && <div className="mb-3 text-xs">{tapResult}</div>}

      <section className="mb-3 space-y-1.5 rounded-md border border-gray-300 p-3">
        <Meter label="Your mic" level={levels.local} note={levels.hasLocal ? undefined : 'no mic yet'} />
        <Meter label="Agent audio" level={levels.remote} note={levels.hasRemote ? undefined : 'no agent track'} />
      </section>

      <section className="mb-3 grid gap-2 rounded-md border border-gray-300 p-3 sm:grid-cols-2">
        <label className="block text-xs">Input (mic)
          <select className="mt-1 block w-full rounded border border-gray-300 px-2 py-1" value={s.inputDeviceId ?? ''}
            onChange={(e) => void liveKitVoice.chooseDevice('audioinput', e.target.value || null)}>
            <option value="">System default (follows changes)</option>
            {d.inputs.filter((x) => x.deviceId !== 'default' && x.deviceId !== 'communications').map((x) => <option key={x.deviceId} value={x.deviceId}>{x.label}</option>)}
          </select>
          <span className="opacity-60">active: {d.inputs.find((x) => x.deviceId === d.activeInput)?.label ?? d.activeInput ?? '—'}</span>
        </label>
        <label className="block text-xs">Output (speaker / headphones)
          <select className="mt-1 block w-full rounded border border-gray-300 px-2 py-1" value={s.outputDeviceId ?? ''}
            onChange={(e) => void liveKitVoice.chooseDevice('audiooutput', e.target.value || null)}>
            <option value="">System default</option>
            {d.outputs.filter((x) => x.deviceId !== 'default' && x.deviceId !== 'communications').map((x) => <option key={x.deviceId} value={x.deviceId}>{x.label}</option>)}
          </select>
          <span className="opacity-60">active: {d.outputs.find((x) => x.deviceId === d.activeOutput)?.label ?? d.activeOutput ?? '—'}</span>
        </label>
        <button type="button" className="justify-self-start text-xs underline" onClick={() => void liveKitVoice.refreshDevices()}>Refresh device list</button>
      </section>

      <section className="mb-3 grid gap-3 rounded-md border border-gray-300 p-3 sm:grid-cols-2">
        <div className="text-xs">
          <div className="mb-1 font-semibold">Capture (applied live)</div>
          {([['echoCancellation', 'echo cancellation'], ['noiseSuppression', 'noise suppression'], ['autoGainControl', 'auto gain']] as const).map(([k, label]) => (
            <label key={k} className="mr-3 inline-flex items-center gap-1">
              <input type="checkbox" checked={s.capture[k]} onChange={(e) => void liveKitVoice.setCapture({ [k]: e.target.checked })} /> {label}
            </label>
          ))}
          <div className="mt-1 opacity-70">
            browser applied: {d.applied
              ? `ec ${String(d.applied.echoCancellation)} · ns ${String(d.applied.noiseSuppression)} · agc ${String(d.applied.autoGainControl)} · ${d.applied.sampleRate ?? '?'} Hz · ${d.applied.channelCount ?? '?'} ch`
              : '—'}
          </div>
        </div>
        <div className="text-xs">
          <div className="mb-1 font-semibold">Publish (next session)</div>
          <label className="mr-3 inline-flex items-center gap-1"><input type="checkbox" checked={s.publish.dtx} onChange={(e) => liveKitVoice.setPublish({ dtx: e.target.checked })} /> dtx</label>
          <label className="mr-3 inline-flex items-center gap-1"><input type="checkbox" checked={s.publish.red} onChange={(e) => liveKitVoice.setPublish({ red: e.target.checked })} /> red</label>
          <select className="rounded border border-gray-300 px-1 py-0.5" value={s.publish.preset} onChange={(e) => liveKitVoice.setPublish({ preset: e.target.value as PresetName })}>
            {(Object.keys(PRESET_BITRATE) as PresetName[]).map((p) => <option key={p} value={p}>{p} ({PRESET_BITRATE[p] / 1000} kbps)</option>)}
          </select>
          <div className="mt-1 opacity-70">
            this session: {d.published ? `dtx ${String(d.published.dtx)} · red ${String(d.published.red)} · ${d.published.preset} (${d.published.bitrate ?? '?'} bps)` : '—'}
          </div>
        </div>
      </section>

      <section className="mb-3 grid gap-3 rounded-md border border-gray-300 p-3 text-xs sm:grid-cols-2">
        <div>
          <div className="mb-1 font-semibold">Outbound (your mic)</div>
          <div>packets sent {fmt(d.outbound?.packetsSent)} · bytes {fmt(d.outbound?.bytesSent)}</div>
          <div>retransmits {fmt(d.outbound?.retransmits)} · target bitrate {fmt(d.outbound?.targetBitrate, ' bps')}</div>
          <div>at the SFU: lost {fmt(d.outbound?.remoteLost)} ({fmt(outLoss, ' %', 2)}) · jitter {fmt(d.outbound?.remoteJitterMs, ' ms', 1)} · rtt {fmt(d.outbound?.rttMs, ' ms')}</div>
        </div>
        <div>
          <div className="mb-1 font-semibold">Inbound (agent audio) {inbound && <span className={verdict.ok ? 'text-green-700' : 'text-red-700'}>{verdict.ok ? '· good' : `· ${verdict.why.join(', ')}`}</span>}</div>
          <div>packets {fmt(inbound?.packetsReceived)} · lost {fmt(inbound?.packetsLost)} ({fmt(inLoss, ' %', 2)}) · jitter {fmt(inbound?.jitterMs, ' ms', 1)}</div>
          <div>jitter buffer {fmt(inbound?.jitterBufferDelayMs, ' ms', 0)} avg</div>
          <div className={inbound && (inbound.concealmentEvents ?? 0) > 2 ? 'font-semibold text-red-700' : ''}>
            concealed samples {fmt(inbound?.concealedSamples)} · concealment events {fmt(inbound?.concealmentEvents)}
          </div>
        </div>
        <div className="opacity-60 sm:col-span-2">every 2 s{d.statsAt ? ` · last ${new Date(d.statsAt).toLocaleTimeString()}` : ''} · good network: loss &lt; 1 %, jitter &lt; 30 ms, concealment events ≈ 0</div>
      </section>

      <section className="mb-3 overflow-x-auto rounded-md border border-gray-300">
        <table className="w-full text-xs">
          <thead className="bg-gray-100 text-left">
            <tr>{['id', 'heard', 'said back', 'speech', 'stt', 'tts first', 'first frame', 'gaps', 'outcome'].map((h) => <th key={h} className="px-2 py-1 font-semibold">{h}</th>)}</tr>
          </thead>
          <tbody>
            {d.utterances.length === 0 && <tr><td colSpan={9} className="px-2 py-2 text-gray-400">No utterances yet.</td></tr>}
            {[...d.utterances].reverse().map((r) => (
              <tr key={r.id} className="border-t border-gray-200 align-top">
                <td className="px-2 py-1 font-mono">{r.id}</td>
                <td className="px-2 py-1">{r.heard ?? '—'}</td>
                <td className="px-2 py-1">{r.said ?? '—'}</td>
                <td className="px-2 py-1 tabular-nums">{fmt(r.speech_s, ' s', 2)}</td>
                <td className="px-2 py-1 tabular-nums">{fmt(r.stt_ms, ' ms')}</td>
                <td className="px-2 py-1 tabular-nums">{fmt(r.tts_first_ms, ' ms')}</td>
                <td className={`px-2 py-1 tabular-nums ${(r.first_frame_ms ?? 0) > 1500 ? 'text-red-700' : ''}`}>{fmt(r.first_frame_ms, ' ms')}</td>
                <td className={`px-2 py-1 tabular-nums ${(r.gaps ?? 0) > 0 ? 'font-semibold text-red-700' : ''}`}>{fmt(r.gaps)}</td>
                <td className={`px-2 py-1 ${r.outcome && r.outcome !== 'spoken' ? 'text-red-700' : ''}`}>{r.outcome ?? '…'}{r.tts_error ? ` (${r.tts_error})` : ''}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="px-2 py-1 text-[11px] opacity-60">first frame = end of speech (or the test-line tap reaching the agent) → the first audio frame pushed to the agent&apos;s track. Network to you is on top.</div>
      </section>

      <pre ref={logRef} className="h-64 overflow-y-auto whitespace-pre-wrap rounded-md bg-[#1F2522] p-3 text-xs text-[#d6e2dc]">
        {d.events.join('\n')}
      </pre>
    </div>
  );
};

export default LiveKitTestPage;
