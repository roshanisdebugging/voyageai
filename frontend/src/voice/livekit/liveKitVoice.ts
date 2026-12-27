/**
 * The real mic's LiveKit session (see voiceEngine.ts). One tap starts a session and the mic stays on; the next tap
 * ends it. A singleton like textVoice, with the methods MicButton calls on it (onMessage, confirm, cancel, draftDone,
 * close), so MicButton handles both engines with the same code.
 *
 * Start (inside the tap): the mic first (a denial costs no session) -> POST /api/voice/token (the open trip is
 * ownership-checked there; only LIVEKIT_VOICE_ALLOWED_USERS get a token) -> join the room -> publish the mic ->
 * wait for the agent (backend/livekit_voice/agent.py) -> send "voice_context" -> listening.
 * The agent's messages are mapped to voiceMessages.ts by liveKitMessages.ts; its voice plays from its audio track.
 *
 * Trust: user and conversation come from the server-signed token / room. "voice_context" (screen, open trip,
 * location, place on screen, voice language) is only a hint the backend checks on every turn: the trip is
 * ownership-checked against the signed user.
 *
 * Ends: a tap; the agent's session_end (2 min without speech, 10 min in total, rate limit, a stage down: see
 * liveKitMessages.SESSION_END_TEXT); the agent leaving without one, or its 5 s heartbeat stopping for 15 s (crashed /
 * stopped); a lost connection that LiveKit can't restore; leaving the page (livekit-client leaves the room on pagehide); logout
 * (MicButton unmounts -> close()). Backup timers here end it too if the agent's never arrive.
 *
 * Never a dead mic: a start that fails for any reason (no https, the LiveKit code not loading, the mic, the token, the
 * room, publishing, no agent in 10 s, anything unexpected) and a session that breaks (the agent gone, the connection
 * lost, an error session_end) switch the page to the text input with the reason (fallBack). Only an expired login (401)
 * doesn't: typing needs the login too. Echo mode and a dev token (tests) show the real error instead.
 *
 * The audio layer (audioSettings.ts has the pure parts):
 *  - Devices: one path, room.switchActiveDevice(kind, id). The Room is built with audioCaptureDefaults (the chosen mic,
 *    the capture constraints) and audioOutput, so a session starts on the chosen devices. RoomEvent.MediaDevicesChanged
 *    re-lists; a mic that follows the system default moves to the new default (Chrome keeps a "default" track on the
 *    device it opened, so the concrete id behind "default" is switched to); a chosen device that disappears is dropped
 *    for the default, with a notice. RoomEvent.MediaDevicesError shows the DOMException's name.
 *  - Capture constraints (echoCancellation, noiseSuppression, autoGainControl; channelCount 1) come from audioSettings
 *    (URL ?ec= ?ns= ?agc=, or setCapture() at runtime: the mic track restarts with them). What the browser actually
 *    applied (getSettings()) is logged and kept in the diagnostics.
 *  - Publish: dtx, red, the bitrate preset (URL ?dtx= ?red= ?preset=, or setPublish(): the next session). adaptiveStream
 *    and dynacast are off (audio only).
 *  - prepareConnection(url, token) right after the token (the token is asked while the mic opens).
 *  - getStats() every 2 s (outbound + inbound audio) and RoomEvent.ConnectionQualityChanged go to the diagnostics store
 *    (subscribeDiag / getDiag: the test page /dev/livekit-test).
 * Echo mode (the token, /api/voice/engine or the agent says "echo"): state.echo is set (MicButton's badge).
 */
import type { ConnectionQuality, LocalAudioTrack, Participant, RemoteAudioTrack, RemoteParticipant, RemoteTrack, Room } from 'livekit-client';
import { getApiBaseUrl, getAuthHeaders, getDefaultFetchOptions } from '../../config/apiConfig';
import type { VoiceServerMessage } from '../voiceMessages';
import { MIC_MSG } from '../micStatus';
import { fallBackToText, LIVE_FALLBACK_TEXT, shouldFallBack } from '../voiceEngine';
import {
  AGENT_GONE_TEXT, AGENT_MISSING_TEXT, AgentWatch, contextMessage, mapAgentMessage, PhaseTracker, SESSION_END_INFO, sessionEndText,
  TtsFallback, type LiveEvent, type LivePhase, type VoiceContext,
} from './liveKitMessages';
import {
  captureOptions, DEFAULT_SETTINGS, deviceAfterChange, parseInbound, parseOutbound, resolveDefaultDevice,
  settingsFromQuery, type AudioSettings, type CaptureSettings, type InboundStats, type OutboundStats, type PublishSettings,
} from './audioSettings';

type LiveKitModule = typeof import('livekit-client');

let lkPromise: Promise<LiveKitModule> | null = null;
/** Loads livekit-client (its own chunk; only in livekit mode). Called early so the tap starts at once. */
export function loadLiveKit(): Promise<LiveKitModule> {
  if (!lkPromise) {
    lkPromise = import('livekit-client');
    lkPromise.catch(() => { lkPromise = null; });   // a failed download is tried again on the next tap
  }
  return lkPromise;
}

const CONNECT_TIMEOUT_MS = 15_000;
const LOAD_TIMEOUT_MS = 15_000;       // livekit-client's download
const TOKEN_TIMEOUT_MS = 10_000;
const MIC_TIMEOUT_MS = 30_000;        // the browser's permission question left unanswered
const AGENT_WAIT_MS = 10_000;
/** Backups for the agent's own limits (120 s idle, 600 s total), a little later so the agent's come first. */
export const IDLE_BACKUP_MS = 150_000;
export const MAX_BACKUP_MS = 630_000;
const HEARD_MS = 3_000;
const NOTICE_MS = 7_000;

export interface LiveNotice { tone: 'error' | 'info'; text: string }
export interface LiveState {
  phase: LivePhase;
  notice: LiveNotice | null;               // why the session didn't start / ended (shown for a few seconds)
  heard: { id: string; text: string } | null; // the last words the mic picked up ("Heard: ..."), for 3 s
  echo: string | null;                     // echo mode ("raw" / "fixed" / "transcript"), from the server or the agent
}

const IDLE_STATE: LiveState = { phase: 'idle', notice: null, heard: null, echo: null };

export interface DeviceOption { deviceId: string; label: string }
export interface UtteranceRow {
  id: string; at: number; heard: string | null; said: string | null; outcome: string | null;
  speech_s: number | null; stt_ms: number | null; tts_first_ms: number | null; first_frame_ms: number | null;
  gaps: number | null; tts_error: string | null;
}
/** Everything the test page shows. Its own store, so MicButton never re-renders on a stats tick. */
export interface LiveDiag {
  inputs: DeviceOption[]; outputs: DeviceOption[];
  activeInput: string | null; activeOutput: string | null;
  settings: AudioSettings;
  applied: MediaTrackSettings | null;      // what the browser actually gave the mic
  published: (PublishSettings & { bitrate: number | null }) | null;   // what this session's mic was published with
  outbound: OutboundStats | null; inbound: InboundStats | null; statsAt: number;
  quality: { local: string; agent: string };
  playbackBlocked: boolean;
  vad: string;                             // idle / speech_started / speech_ended / transcribing / speaking / ...
  agentMode: Record<string, unknown> | null;
  utterances: UtteranceRow[];              // the last 20
  events: string[];                        // the last 80 log lines
  connected: boolean;
}
const MAX_ROWS = 20;
const MAX_EVENTS = 80;
const STATS_MS = 2_000;
const initialSettings = (): AudioSettings =>
  typeof window === 'undefined' ? DEFAULT_SETTINGS : settingsFromQuery(window.location.search);

/** The token route's refusals, in words. */
export function tokenErrorText(status: number): string {
  if (status === 401) return 'Your login has expired. Please log in again.';
  if (status === 429) return 'Too many voice sessions. Try again in a minute.';
  return LIVE_FALLBACK_TEXT;
}

function withTimeout<T>(p: Promise<T>, ms: number): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout')), ms);
    p.then((v) => { clearTimeout(t); resolve(v); }, (e) => { clearTimeout(t); reject(e); });
  });
}

/** An error as "Name: message" (a DOMException's name is what tells mic failures apart). */
function errText(err: unknown): string {
  if (err instanceof Error) return `${err.name}: ${err.message}`.slice(0, 200);
  return String(err).slice(0, 200);
}

class LiveKitVoice {
  private state: LiveState = IDLE_STATE;
  private stateListeners = new Set<() => void>();
  private listeners = new Set<(msg: VoiceServerMessage) => void>();
  private room: Room | null = null;
  private mic: LocalAudioTrack | null = null;
  private audioEl: HTMLAudioElement | null = null;
  private tracker = new PhaseTracker();
  private ttsFallback = new TtsFallback();
  private agentWatch = new AgentWatch();
  private contextSource: (() => VoiceContext) | null = null;
  private lastContext = '';
  private agentIdentity: string | null = null;
  private reconnecting = false;
  private session = 0;          // bumped by every start / stop: a stale start's late steps stop themselves
  private startedAt = 0;
  private lastActivity = 0;
  private tickTimer: ReturnType<typeof setInterval> | null = null;
  private heardTimer: ReturnType<typeof setTimeout> | null = null;
  private noticeTimer: ReturnType<typeof setTimeout> | null = null;
  private requestSeq = 0;
  private unlockAudio: (() => void) | null = null;
  private lk: LiveKitModule | null = null;
  private statsTimer: ReturnType<typeof setInterval> | null = null;
  private agentTrack: RemoteAudioTrack | null = null;
  private devToken: { url: string; token: string } | null = null;
  private activeInputConcrete: string | null = null;   // the real device behind the mic now (see resolveDefaultDevice)
  private lastDevices: { inputs: MediaDeviceInfo[]; outputs: MediaDeviceInfo[] } = { inputs: [], outputs: [] };
  private diag: LiveDiag = {
    inputs: [], outputs: [], activeInput: null, activeOutput: null, settings: initialSettings(), applied: null,
    published: null, outbound: null, inbound: null, statsAt: 0, quality: { local: '-', agent: '-' },
    playbackBlocked: false, vad: 'idle', agentMode: null, utterances: [], events: [], connected: false,
  };
  private diagListeners = new Set<() => void>();

  // ---- state for React (useSyncExternalStore) ----
  subscribe = (fn: () => void): (() => void) => {
    this.stateListeners.add(fn);
    return () => { this.stateListeners.delete(fn); };
  };

  getState = (): LiveState => this.state;

  private set(patch: Partial<LiveState>) {
    this.state = { ...this.state, ...patch };
    this.stateListeners.forEach((fn) => fn());
  }

  // ---- diagnostics for the test page (useSyncExternalStore) ----
  subscribeDiag = (fn: () => void): (() => void) => {
    this.diagListeners.add(fn);
    return () => { this.diagListeners.delete(fn); };
  };

  getDiag = (): LiveDiag => this.diag;

  private setDiag(patch: Partial<LiveDiag>) {
    this.diag = { ...this.diag, ...patch };
    this.diagListeners.forEach((fn) => fn());
  }

  /** One line in the test page's log, and the console (never only on screen). */
  private log(line: string, level: 'info' | 'warn' | 'error' = 'info') {
    (level === 'error' ? console.error : level === 'warn' ? console.warn : console.info)('[livekit]', line);
    this.setDiag({ events: [...this.diag.events, `${new Date().toLocaleTimeString()}  ${line}`].slice(-MAX_EVENTS) });
  }

  /** Echo mode as the server / agent reports it (MicButton's badge). A different mode from another source is logged. */
  noteEcho(mode: unknown, from: string) {
    const echo = typeof mode === 'string' && mode ? mode.slice(0, 20) : null;
    if (!echo || echo === this.state.echo) return;
    if (this.state.echo) this.log(`echo mode mismatch: ${this.state.echo} before, ${echo} from ${from}`, 'warn');
    this.set({ echo });
  }

  /** The test page with a dev_token.py token (?url=&token=): joins with it, no backend call. */
  useDevToken(token: { url: string; token: string } | null) {
    this.devToken = token;
  }

  // ---- audio settings ----
  /** Capture toggles: applied now (the mic track restarts with them) and to every later session. */
  async setCapture(patch: Partial<CaptureSettings>) {
    const capture = { ...this.diag.settings.capture, ...patch };
    this.setDiag({ settings: { ...this.diag.settings, capture } });
    const room = this.room;
    if (room) room.options.audioCaptureDefaults = { ...room.options.audioCaptureDefaults, ...captureOptions(capture, null) };
    if (!this.mic) return;
    try {
      await this.mic.restartTrack(captureOptions(capture, this.activeInputConcrete ?? this.diag.settings.inputDeviceId));
      this.readApplied('constraints changed');
    } catch (err) {
      this.log(`mic restart with new constraints failed: ${errText(err)}`, 'error');
    }
  }

  /** Publish toggles: dtx / red / preset. They apply when the mic is published: the next session. */
  setPublish(patch: Partial<PublishSettings>) {
    this.setDiag({ settings: { ...this.diag.settings, publish: { ...this.diag.settings.publish, ...patch } } });
    if (this.room) this.log('publish settings: the change takes effect on the next session');
  }

  /** A device picked on the test page (null = follow the system default). The one path: room.switchActiveDevice. */
  async chooseDevice(kind: 'audioinput' | 'audiooutput', deviceId: string | null) {
    const key = kind === 'audioinput' ? 'inputDeviceId' : 'outputDeviceId';
    this.setDiag({ settings: { ...this.diag.settings, [key]: deviceId } });
    const room = this.room;
    if (!room) return;   // used when the next session's Room is built
    const target = deviceId ?? (kind === 'audioinput' ? resolveDefaultDevice(this.lastDevices.inputs) : 'default');
    if (target) await this.switchDevice(room, kind, target, 'chosen');
  }

  private async switchDevice(room: Room, kind: 'audioinput' | 'audiooutput', deviceId: string, why: string) {
    try {
      const ok = await room.switchActiveDevice(kind, deviceId);
      if (kind === 'audioinput') this.activeInputConcrete = deviceId;
      this.log(`${kind} -> ${this.label(kind, deviceId)} (${why})${ok ? '' : ': the browser did not confirm the switch'}`, ok ? 'info' : 'warn');
      this.setDiag(kind === 'audioinput' ? { activeInput: deviceId } : { activeOutput: deviceId });
      if (kind === 'audioinput') this.readApplied('device switched');
    } catch (err) {
      this.log(`switch ${kind} to ${this.label(kind, deviceId)} failed: ${errText(err)}`, 'error');
      this.showNotice(`Couldn't switch the ${kind === 'audioinput' ? 'microphone' : 'speaker'}: ${errText(err)}`, 'error');
    }
  }

  private label(kind: 'audioinput' | 'audiooutput', id: string): string {
    const list = kind === 'audioinput' ? this.diag.inputs : this.diag.outputs;
    return list.find((d) => d.deviceId === id)?.label || id.slice(0, 12);
  }

  /** Lists the devices (no permission prompt: it runs once the mic is allowed). */
  async refreshDevices(): Promise<void> {
    const lk = this.lk ?? await loadLiveKit();
    try {
      const [inputs, outputs] = await Promise.all([lk.Room.getLocalDevices('audioinput', false), lk.Room.getLocalDevices('audiooutput', false)]);
      const opt = (d: MediaDeviceInfo): DeviceOption => ({ deviceId: d.deviceId, label: d.label || d.deviceId.slice(0, 12) });
      this.lastDevices = { inputs, outputs };
      this.setDiag({ inputs: inputs.map(opt), outputs: outputs.map(opt) });
    } catch (err) {
      this.log(`listing devices failed: ${errText(err)}`, 'error');
    }
  }

  /** RoomEvent.MediaDevicesChanged: re-list; the mic follows the default (or leaves a chosen device that is gone). */
  private async onDevicesChanged(room: Room, my: number) {
    await this.refreshDevices();
    if (my !== this.session) return;
    const { inputs, outputs } = this.lastDevices;
    const s = this.diag.settings;
    const input = deviceAfterChange(inputs, s.inputDeviceId, this.activeInputConcrete);
    if (input.lost) {
      this.setDiag({ settings: { ...this.diag.settings, inputDeviceId: null } });
      this.showNotice('Your microphone was disconnected. Using the default one.', 'info');
    }
    if (input.target) await this.switchDevice(room, 'audioinput', input.target, input.lost ? 'chosen mic gone' : 'system default changed');
    const outputLost = !!s.outputDeviceId && !outputs.some((d) => d.deviceId === s.outputDeviceId);
    if (outputLost) {
      this.setDiag({ settings: { ...this.diag.settings, outputDeviceId: null } });
      this.showNotice('Your speaker / headphones were disconnected. Using the default output.', 'info');
      await this.switchDevice(room, 'audiooutput', 'default', 'chosen output gone');
    }
    this.log(`devices changed: ${inputs.length} inputs, ${outputs.length} outputs${input.target || outputLost ? '' : ' (nothing to switch)'}`);
  }

  /** What the browser actually applied to the mic (not what was asked). */
  private readApplied(why: string) {
    const track = this.mic?.mediaStreamTrack;
    if (!track) return;
    const applied = track.getSettings();
    this.setDiag({ applied, activeInput: this.activeInputConcrete ?? applied.deviceId ?? null });
    this.log(`mic applied (${why}): ${JSON.stringify({ device: this.label('audioinput', applied.deviceId ?? ''), sampleRate: applied.sampleRate,
      channelCount: applied.channelCount, echoCancellation: applied.echoCancellation, noiseSuppression: applied.noiseSuppression,
      autoGainControl: applied.autoGainControl })}`);
  }

  // ---- stats ----
  private startStats(my: number) {
    if (this.statsTimer) clearInterval(this.statsTimer);
    const poll = async () => {
      if (my !== this.session) return;
      const [out, inn] = await Promise.all([
        this.mic?.getRTCStatsReport().catch(() => undefined),
        this.agentTrack?.getRTCStatsReport().catch(() => undefined),
      ]);
      if (my !== this.session) return;
      this.setDiag({
        outbound: out ? parseOutbound(out.values() as Iterable<Record<string, unknown>>) : null,
        inbound: inn ? parseInbound(inn.values() as Iterable<Record<string, unknown>>) : null,
        statsAt: Date.now(),
      });
    };
    this.statsTimer = setInterval(() => { void poll(); }, STATS_MS);
  }

  /** Level meters for the test page: the local mic and the agent's audio (0..1), from livekit-client's analyser. */
  async meters(): Promise<{ local: (() => number) | null; remote: (() => number) | null; cleanup: () => void }> {
    const lk = this.lk ?? await loadLiveKit();
    const local = this.mic ? lk.createAudioAnalyser(this.mic, { cloneTrack: true }) : null;
    const remote = this.agentTrack ? lk.createAudioAnalyser(this.agentTrack) : null;
    return {
      local: local?.calculateVolume ?? null,
      remote: remote?.calculateVolume ?? null,
      cleanup: () => { void local?.cleanup(); void remote?.cleanup(); },
    };
  }

  /** The test page's "Speak test line": the agent says ECHO_FIXED_TEXT with no speech from the user (echo mode). */
  speakTestLine(): boolean {
    if (!this.room || !this.agentIdentity) return false;
    void this.publish('voice_control', JSON.stringify({ type: 'echo_speak_test' }));
    this.log('speak test line sent');
    return true;
  }

  /** The test page's "Unlock audio": playback the browser blocked. */
  async unlockPlayback() {
    try {
      await this.room?.startAudio();
      this.setDiag({ playbackBlocked: !(this.room?.canPlaybackAudio ?? true) });
    } catch (err) {
      this.log(`unlock audio failed: ${errText(err)}`, 'error');
    }
  }

  /** A raw agent message -> the test page's utterance table / VAD state / log. */
  private diagMessage(raw: unknown) {
    if (!raw || typeof raw !== 'object') return;
    const m = raw as Record<string, unknown>;
    const id = typeof m.id === 'string' ? m.id : null;
    const row = (patch: Partial<UtteranceRow>) => {
      if (!id) return;
      const rows = [...this.diag.utterances];
      const i = rows.findIndex((r) => r.id === id);
      const base: UtteranceRow = i >= 0 ? rows[i] : { id, at: Date.now(), heard: null, said: null, outcome: null, speech_s: null,
        stt_ms: null, tts_first_ms: null, first_frame_ms: null, gaps: null, tts_error: null };
      const next = { ...base, ...patch };
      if (i >= 0) rows[i] = next; else rows.push(next);
      this.setDiag({ utterances: rows.slice(-MAX_ROWS) });
    };
    const n = (v: unknown) => (typeof v === 'number' ? v : null);
    switch (m.type) {
      case 'vad': if (typeof m.state === 'string') this.setDiag({ vad: m.state }); break;
      case 'transcript': {
        const sarvam = ((m.results as Record<string, Record<string, unknown>> | undefined)?.sarvam) ?? {};
        row({ heard: sarvam.error ? `(stt error: ${String(sarvam.error)})` : String(sarvam.text ?? '') });
        break;
      }
      case 'echo_reply': row({ said: typeof m.text === 'string' ? m.text : null }); break;
      case 'reply_audio':
        if (m.tts_error) {
          row({ tts_error: String(m.tts_error) });
          this.log(`${id}: tts failed: ${String(m.tts_error)}`, 'error');
        } else this.setDiag({ vad: 'speaking' });
        break;
      case 'reply_audio_done': this.setDiag({ vad: 'idle' }); row({ gaps: n(m.gaps) }); break;
      case 'echo_timing':
        row({ outcome: typeof m.outcome === 'string' ? m.outcome : null, speech_s: n(m.speech_s), stt_ms: n(m.stt_ms),
          tts_first_ms: n(m.tts_first_ms), first_frame_ms: n(m.first_frame_ms), gaps: n(m.gaps),
          tts_error: typeof m.tts_error === 'string' ? m.tts_error : null });
        break;
      case 'agent_mode': this.setDiag({ agentMode: m }); this.log(`agent mode: ${JSON.stringify(m)}`); break;
      case 'error': this.log(`agent error (${String(m.stage ?? '')}): ${String(m.code ?? '')} ${String(m.message ?? '')}`, 'error'); break;
      case 'session_end': this.log(`session_end: ${String(m.reason ?? '')}`, 'warn'); break;
      default: break;
    }
  }

  // ---- the API MicButton uses (textVoice has the same) ----
  onMessage(fn: (msg: VoiceServerMessage) => void): () => void {
    this.listeners.add(fn);
    return () => { this.listeners.delete(fn); };
  }

  private emit(msg: VoiceServerMessage) {
    this.listeners.forEach((fn) => fn(msg));
  }

  /** The Confirm card's Confirm (the agent forwards it; the reply is a confirm_result).
   *  The conversation is the room and the open trip comes from voice_context, so the first and last arguments are
   *  only there to match textVoice.confirm. */
  confirm(_conversationId: string, pendingId: string, _tripId: string | null = null): boolean {
    return this.control('confirm', pendingId);
  }

  cancel(_conversationId: string, pendingId: string): boolean {
    return this.control('cancel', pendingId);
  }

  draftDone(_conversationId: string): boolean {
    return this.control('draft_done', null);
  }

  /** Ends the session (logout / the mic button going away). */
  close() {
    if (this.state.phase !== 'idle') this.stop();
  }

  // ---- context ----
  /** Where the page's current context comes from (set once by useLiveKitVoice). */
  setContextSource(source: (() => VoiceContext) | null) {
    this.contextSource = source;
  }

  /** Sends voice_context when it changed (or always with force), once the agent is in the room. */
  pushContext(force = false) {
    if (!this.room || !this.agentIdentity || !this.contextSource) return;
    const text = contextMessage(this.contextSource());
    if (!force && text === this.lastContext) return;
    this.lastContext = text;
    void this.publish('voice_context', text);
  }

  // ---- session ----
  /** The mic tap: starts a session, or ends the running one. Call it directly from the tap handler. */
  toggle() {
    if (this.state.phase === 'idle') void this.start();
    else this.stop();
  }

  private async start() {
    const my = ++this.session;
    try {
      await this.run(my);
    } catch (err) {   // nothing below should throw; if it does, never a button stuck on "Connecting"
      this.log(`start failed: ${errText(err)}`, 'error');
      this.fallBack(my);
    }
  }

  private async run(my: number) {
    this.clearNotice();
    this.tracker.reset();
    this.ttsFallback.reset();
    this.set({ phase: 'connecting', heard: null });
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) return this.fallBack(my, MIC_MSG.insecure);
    this.ensureAudioElement();

    let lk: LiveKitModule;
    try {
      lk = await withTimeout(loadLiveKit(), LOAD_TIMEOUT_MS);
    } catch (err) {
      this.log(`loading livekit-client failed: ${errText(err)}`, 'error');
      return this.fallBack(my);   // blocked, or the network
    }
    if (my !== this.session) return;

    this.lk = lk;
    const settings = this.diag.settings;
    this.setDiag({ utterances: [], outbound: null, inbound: null, applied: null, published: null, agentMode: null, vad: 'idle',
      quality: { local: '-', agent: '-' } });

    // The token is asked now, while the mic opens: minting one starts nothing (the room and the agent's job only exist
    // once we connect, after the mic is allowed).
    const tripId = this.contextSource?.().trip_id ?? null;
    const tokenAnswer = this.devToken ? null : this.requestToken(tripId);
    tokenAnswer?.catch(() => {});   // handled below, after the mic

    // 1. The mic first: a denial (or no mic) never starts a LiveKit session.
    let mic: LocalAudioTrack;
    try {
      const opening = lk.createLocalAudioTrack(captureOptions(settings.capture, settings.inputDeviceId));
      let late = false;
      opening.then((track) => { if (late) track.stop(); }, () => {});   // allowed after we gave up: the mic goes off again
      mic = await withTimeout(opening, MIC_TIMEOUT_MS).catch((err) => { late = true; throw err; });
    } catch (err) {
      const name = (err as DOMException)?.name;
      this.log(`mic failed: ${errText(err)}`, 'error');
      return this.fallBack(my, name === 'NotAllowedError' || name === 'SecurityError' ? MIC_MSG.denied
        : name === 'NotFoundError' ? MIC_MSG.noMic
        : name === 'OverconstrainedError' && settings.inputDeviceId ? "The chosen microphone isn't available."
        : (err as Error)?.message === 'timeout' ? MIC_MSG.denied
        : MIC_MSG.micFailed);
    }
    if (my !== this.session) { mic.stop(); return; }
    this.mic = mic;
    await this.refreshDevices();   // labels are readable now that the mic is allowed
    if (my !== this.session) return;
    this.activeInputConcrete = settings.inputDeviceId ?? resolveDefaultDevice(this.lastDevices.inputs);
    this.readApplied('session start');

    // 2. The token: login, the allowlist and the open trip's ownership are checked by the server (echo mode: login
    // only). A dev_token.py token (the test page's ?url=&token=) needs no backend.
    let token: { url: string; token: string; echo?: string };
    if (this.devToken) {
      token = this.devToken;
      this.log('using the dev token from the page URL');
    } else {
      try {
        let res = await tokenAnswer!;
        if (res.status === 404 && tripId) res = await this.requestToken(null);   // that trip isn't the user's: none
        if (!res.ok) {
          this.log(`token request failed: HTTP ${res.status}`, 'error');
          if (this.state.echo) return this.fail(my, `Echo mode: the token was refused (HTTP ${res.status}).`);
          return shouldFallBack(res.status) ? this.fallBack(my, tokenErrorText(res.status)) : this.fail(my, tokenErrorText(res.status));
        }
        token = await res.json();
      } catch (err) {
        this.log(`token request failed: ${errText(err)}`, 'error');
        if (this.state.echo) return this.fail(my, `Echo mode: the token request failed (${errText(err)}).`);
        return this.fallBack(my);   // network
      }
    }
    if (my !== this.session) return;
    this.noteEcho(token.echo, 'token');

    // 3. The room (built on the chosen devices and settings), then the mic, then wait for the agent.
    const pub = settings.publish;
    const room = new lk.Room({
      adaptiveStream: false,   // audio only: both only matter for video
      dynacast: false,
      audioCaptureDefaults: captureOptions(settings.capture, this.activeInputConcrete),
      audioOutput: { deviceId: settings.outputDeviceId ?? 'default' },
      publishDefaults: { dtx: pub.dtx, red: pub.red, audioPreset: lk.AudioPresets[pub.preset] },
    });
    this.room = room;
    this.wire(lk, room, my);
    const prepareFrom = Date.now();
    await room.prepareConnection(token.url, token.token).catch((err) => this.log(`prepareConnection failed: ${errText(err)}`, 'warn'));
    this.log(`prepareConnection ${Date.now() - prepareFrom} ms`);
    try {
      const connectFrom = Date.now();
      await withTimeout(room.connect(token.url, token.token), CONNECT_TIMEOUT_MS);
      this.log(`connected in ${Date.now() - connectFrom} ms`);
    } catch (err) {
      this.log(`room connect failed: ${errText(err)}`, 'error');
      return this.fallBack(my, undefined, `LiveKit connect failed: ${errText(err)}`);   // LiveKit itself unreachable
    }
    if (my !== this.session) return;
    this.setDiag({ connected: true, activeOutput: settings.outputDeviceId ?? 'default' });
    void room.startAudio().catch(() => {});   // the agent's voice (unlocked by this tap)
    try {
      await room.localParticipant.publishTrack(mic, {
        source: lk.Track.Source.Microphone, dtx: pub.dtx, red: pub.red, audioPreset: lk.AudioPresets[pub.preset],
      });
      const bitrate = lk.AudioPresets[pub.preset]?.maxBitrate ?? null;
      this.setDiag({ published: { ...pub, bitrate } });
      this.log(`mic published: dtx ${pub.dtx}, red ${pub.red}, preset ${pub.preset} (${bitrate ?? '?'} bps)`);
    } catch (err) {
      this.log(`publish failed: ${errText(err)}`, 'error');
      return this.fallBack(my, MIC_MSG.micFailed);
    }
    this.startStats(my);
    const agent = await this.waitForAgent(lk, room, AGENT_WAIT_MS);
    if (my !== this.session) return;
    if (!agent) {
      this.log(`no agent joined within ${AGENT_WAIT_MS / 1000} s`, 'error');
      return this.fallBack(my, AGENT_MISSING_TEXT, 'No echo agent joined in 10 s. Is agent.py running with VOICE_ECHO_MODE=1?');
    }
    this.agentIdentity = agent;
    this.log(`agent ${agent} joined`);
    this.startedAt = this.lastActivity = Date.now();
    this.agentWatch.reset(this.startedAt);
    this.pushContext(true);
    this.set({ phase: 'listening' });
    this.tickTimer = setInterval(() => this.tick(), 1000);
  }

  private requestToken(tripId: string | null): Promise<Response> {
    return fetch(`${getApiBaseUrl()}/api/voice/token`, {
      ...getDefaultFetchOptions(),
      method: 'POST',
      headers: { ...getAuthHeaders(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ trip_id: tripId }),
      signal: AbortSignal.timeout(TOKEN_TIMEOUT_MS),
    });
  }

  private waitForAgent(lk: LiveKitModule, room: Room, ms: number): Promise<string | null> {
    const find = () => {
      const all = Array.from(room.remoteParticipants.values());
      return (all.find((p) => p.isAgent) ?? all[0])?.identity ?? null;   // only the user and the agent are here
    };
    const now = find();
    if (now) return Promise.resolve(now);
    return new Promise((resolve) => {
      const done = (value: string | null) => {
        clearTimeout(timer);
        room.off(lk.RoomEvent.ParticipantConnected, onJoin);
        room.off(lk.RoomEvent.Disconnected, onGone);
        resolve(value);
      };
      const onJoin = (p: RemoteParticipant) => done(p.identity);
      const onGone = () => done(null);
      const timer = setTimeout(() => done(null), ms);
      room.on(lk.RoomEvent.ParticipantConnected, onJoin);
      room.on(lk.RoomEvent.Disconnected, onGone);
    });
  }

  private wire(lk: LiveKitModule, room: Room, my: number) {
    const E = lk.RoomEvent;
    const decoder = new TextDecoder();
    room
      .on(E.DataReceived, (payload: Uint8Array, participant?: RemoteParticipant, _kind?: unknown, topic?: string) => {
        if (my !== this.session || !participant || participant.identity !== this.agentIdentity) return;
        let raw: unknown;
        try {
          raw = JSON.parse(decoder.decode(payload));
        } catch {
          return;
        }
        this.diagMessage(raw);
        const events = mapAgentMessage(topic, raw);
        const heartbeat = events.length === 1 && events[0].kind === 'alive';
        this.agentWatch.heard(Date.now(), heartbeat);
        if (heartbeat) {   // the agent is running; not user activity (the idle timer keeps counting)
          const beat = events[0] as { kind: 'alive'; echo?: string };
          if (beat.echo) this.noteEcho(beat.echo, 'agent');
          return;
        }
        this.lastActivity = Date.now();
        events.forEach((ev) => this.handle(ev));
      })
      .on(E.TrackSubscribed, (track: RemoteTrack) => {
        if (track.kind !== lk.Track.Kind.Audio) return;
        this.agentTrack = track as RemoteAudioTrack;
        if (this.audioEl) track.attach(this.audioEl);
        this.log('agent audio track subscribed');
      })
      .on(E.TrackUnsubscribed, (track: RemoteTrack) => {
        if (track.kind !== lk.Track.Kind.Audio) return;
        track.detach();
        if (this.agentTrack === track) this.agentTrack = null;
      })
      .on(E.MediaDevicesChanged, () => {
        if (my === this.session) void this.onDevicesChanged(room, my);
      })
      .on(E.MediaDevicesError, (err: Error, kind?: MediaDeviceKind) => {
        if (my !== this.session) return;
        const name = (err as DOMException)?.name || 'Error';
        this.log(`media device error (${kind ?? 'unknown kind'}): ${name}: ${err.message}`, 'error');
        this.showNotice(`${kind === 'audiooutput' ? 'Speaker' : 'Microphone'} error: ${name}`, 'error');
      })
      .on(E.ActiveDeviceChanged, (kind: MediaDeviceKind, deviceId: string) => {
        if (my !== this.session) return;
        if (kind === 'audioinput') this.setDiag({ activeInput: deviceId });
        if (kind === 'audiooutput') this.setDiag({ activeOutput: deviceId });
      })
      .on(E.ConnectionQualityChanged, (quality: ConnectionQuality, p: Participant) => {
        if (my !== this.session) return;
        const local = p.identity === room.localParticipant.identity;
        this.setDiag({ quality: { ...this.diag.quality, [local ? 'local' : 'agent']: String(quality) } });
        if (String(quality) === 'poor' || String(quality) === 'lost') this.log(`connection quality (${local ? 'you' : 'agent'}): ${quality}`, 'warn');
      })
      .on(E.ParticipantDisconnected, (p: RemoteParticipant) => {
        // Without a session_end first (that one stops the session itself): the agent crashed or was stopped.
        if (my === this.session && p.identity === this.agentIdentity) this.fallBack(my, AGENT_GONE_TEXT);
      })
      .on(E.ActiveSpeakersChanged, (speakers: Participant[]) => {
        if (my !== this.session) return;
        if (speakers.some((p) => p.identity === room.localParticipant.identity)) {
          this.lastActivity = Date.now();
          this.pushContext();   // the user started speaking: the agent gets what is on screen now
        }
      })
      .on(E.Reconnecting, () => {
        if (my !== this.session) return;
        this.log('reconnecting…', 'warn');
        this.reconnecting = true;
        this.refreshPhase();
      })
      .on(E.Reconnected, () => {
        if (my !== this.session) return;
        this.log('reconnected');
        this.reconnecting = false;
        this.agentWatch.resumed(Date.now());
        this.pushContext(true);
        this.refreshPhase();
      })
      .on(E.Disconnected, (reason?: unknown) => {
        // Our own stop() has already bumped the session; anything else is a lost connection or a deleted room.
        if (my === this.session && this.state.phase !== 'idle') {
          this.log(`disconnected (reason ${String(reason ?? 'unknown')})`, 'error');
          this.fallBack(my, this.state.phase === 'connecting' ? undefined : 'Lost connection to the voice server.');
        }
      })
      .on(E.AudioPlaybackStatusChanged, () => {
        if (my !== this.session) return;
        this.setDiag({ playbackBlocked: !room.canPlaybackAudio });
        if (room.canPlaybackAudio) return;
        this.log('the browser blocked the agent audio (tap to unlock)', 'warn');
        // The browser blocked the agent's voice: the next tap anywhere unlocks it.
        this.showNotice('Tap anywhere to hear Cruiser.', 'info');
        if (!this.unlockAudio) {
          this.unlockAudio = () => {
            document.removeEventListener('pointerdown', this.unlockAudio!);
            this.unlockAudio = null;
            void this.room?.startAudio().catch(() => {});
          };
          document.addEventListener('pointerdown', this.unlockAudio);
        }
      });
  }

  private handle(ev: LiveEvent) {
    if (ev.kind === 'server') {
      this.emit(ev.msg);
      return;
    }
    if (ev.kind === 'session_end') {
      if (SESSION_END_INFO.has(ev.reason)) this.stop(sessionEndText(ev.reason), 'info');
      else this.fallBack(this.session, sessionEndText(ev.reason));
      return;
    }
    if (ev.kind === 'agent_mode') {
      this.noteEcho(ev.echo, 'agent');
      return;
    }
    const tts = this.ttsFallback.apply(ev);   // TTS failed: show the reply's text (and once, the notice)
    if (tts) this.emit({ type: 'live_info', text: tts.notice ? (tts.show ? `${tts.notice}: ${tts.show}` : tts.notice) : tts.show });
    if (ev.kind === 'heard') {
      if (this.heardTimer) clearTimeout(this.heardTimer);
      this.set({ heard: { id: ev.id, text: ev.text } });
      this.heardTimer = setTimeout(() => this.set({ heard: null }), HEARD_MS);
    }
    this.tracker.apply(ev, Date.now());
    this.refreshPhase();
  }

  private refreshPhase() {
    if (this.state.phase === 'idle' || this.state.phase === 'connecting') return;
    const phase = this.reconnecting ? 'reconnecting' : this.tracker.phase();
    if (phase !== this.state.phase) this.set({ phase });
  }

  /** Every second: the stuck-message sweep and the backup timers. */
  private tick() {
    const now = Date.now();
    if (this.agentWatch.gone(now, this.reconnecting)) {   // heartbeats stopped: the agent crashed or was stopped
      this.fallBack(this.session, AGENT_GONE_TEXT);
      return;
    }
    this.tracker.sweep(now);
    this.refreshPhase();
    if (this.tracker.busy()) this.lastActivity = now;
    if (now - this.startedAt > MAX_BACKUP_MS) this.stop(sessionEndText('max_length'), 'info');
    else if (now - this.lastActivity > IDLE_BACKUP_MS) this.stop(sessionEndText('idle'), 'info');
  }

  private control(type: 'confirm' | 'cancel' | 'draft_done', pendingId: string | null): boolean {
    if (!this.room || !this.agentIdentity || this.state.phase === 'connecting') return false;
    this.pushContext();   // the agent sends the open trip with it (checked by the backend)
    this.lastActivity = Date.now();
    const request_id = `r${++this.requestSeq}`;
    void this.publish('voice_control', JSON.stringify({ type, pending_id: pendingId, request_id })).then((sent) => {
      if (!sent && type !== 'draft_done') {
        this.emit({ type: 'confirm_result', pending_id: pendingId, ok: false, reply_text: MIC_MSG.lost, ui_actions: [] });
      }
    });
    return true;
  }

  private async publish(topic: string, text: string): Promise<boolean> {
    const room = this.room;
    if (!room || room.state !== 'connected') return false;
    try {
      await room.localParticipant.publishData(new TextEncoder().encode(text), { reliable: true, topic });
      return true;
    } catch {
      return false;
    }
  }

  private ensureAudioElement() {
    if (this.audioEl || typeof document === 'undefined') return;
    const el = document.createElement('audio');
    el.autoplay = true;
    el.setAttribute('data-voice-agent-audio', '');
    el.style.display = 'none';
    document.body.appendChild(el);
    this.audioEl = el;
  }

  private fail(my: number, text: string) {
    if (my === this.session) this.stop(text, 'error');
  }

  /** LiveKit can't be used: ends this attempt / session and switches the page to the text input, which shows why.
   *  Tests (echo mode, a dev token) stay on LiveKit and show the error itself (testText where the user's says less). */
  private fallBack(my: number, text: string = LIVE_FALLBACK_TEXT, testText: string = text) {
    if (my !== this.session) return;
    if (this.state.echo || this.devToken) return this.stop(testText, 'error');
    this.stop();
    fallBackToText(text);
  }

  /** Ends the session: the mic stops, the room is left (the agent then clears the call's memory). */
  private stop(text?: string, tone: LiveNotice['tone'] = 'info') {
    this.session++;
    if (this.tickTimer) clearInterval(this.tickTimer);
    if (this.heardTimer) clearTimeout(this.heardTimer);
    this.tickTimer = this.heardTimer = null;
    if (this.statsTimer) clearInterval(this.statsTimer);
    this.statsTimer = null;
    this.agentTrack = null;
    this.activeInputConcrete = null;
    if (this.diag.connected) this.setDiag({ connected: false, vad: 'idle', playbackBlocked: false });
    if (this.unlockAudio) document.removeEventListener('pointerdown', this.unlockAudio);
    this.unlockAudio = null;
    this.tracker.reset();
    this.ttsFallback.reset();
    this.reconnecting = false;
    this.agentIdentity = null;
    this.lastContext = '';
    const room = this.room;
    const mic = this.mic;
    this.room = null;
    this.mic = null;
    mic?.stop();
    void room?.disconnect().catch(() => {});
    if (this.audioEl) this.audioEl.srcObject = null;
    this.set({ phase: 'idle', heard: null });
    if (text) this.showNotice(text, tone);
  }

  private showNotice(text: string, tone: LiveNotice['tone']) {
    if (this.noticeTimer) clearTimeout(this.noticeTimer);
    this.set({ notice: { tone, text } });
    this.noticeTimer = setTimeout(() => this.set({ notice: null }), NOTICE_MS);
  }

  private clearNotice() {
    if (this.noticeTimer) clearTimeout(this.noticeTimer);
    this.noticeTimer = null;
    if (this.state.notice) this.set({ notice: null });
  }
}

export const liveKitVoice = new LiveKitVoice();
export const LIVE_IDLE_STATE = IDLE_STATE;
