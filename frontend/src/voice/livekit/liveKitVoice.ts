/**
 * The real mic's LiveKit session (VITE_VOICE_ENGINE=livekit; see voiceEngine.ts). One tap starts a session and the
 * mic stays on; the next tap ends it. A singleton like voiceSocket, with the methods MicButton already calls on it
 * (onMessage, confirm, cancel, draftDone, close), so MicButton handles both engines with the same code.
 *
 * Start (inside the tap): the mic first (a denial costs no session) -> POST /api/voice/token (the open trip is
 * ownership-checked there; only LIVEKIT_VOICE_ALLOWED_USERS get a token) -> join the room -> publish the mic ->
 * wait for the agent (backend/livekit_voice/agent.py) -> send "voice_context" -> listening.
 * The agent's messages are mapped to /ws/voice's by liveKitMessages.ts; its voice plays from its audio track.
 *
 * Trust: user and conversation come from the server-signed token / room. "voice_context" (screen, open trip,
 * location, place on screen, voice language) is only a hint the backend checks on every turn: the trip is
 * ownership-checked against the signed user, as /ws/voice's "start".
 *
 * Ends: a tap; the agent's session_end (2 min without speech, 10 min in total, rate limit, a stage down: see
 * liveKitMessages.SESSION_END_TEXT); the agent leaving without one, or its 5 s heartbeat stopping for 15 s (crashed /
 * stopped: "Voice stopped. Tap to try again."); a lost
 * connection that LiveKit can't restore; leaving the page (livekit-client leaves the room on pagehide); logout
 * (MicButton unmounts -> close()). Backup timers here end it too if the agent's never arrive.
 */
import type { LocalAudioTrack, Participant, RemoteParticipant, RemoteTrack, Room } from 'livekit-client';
import { getApiBaseUrl, getAuthHeaders, getDefaultFetchOptions } from '../../config/apiConfig';
import type { VoiceServerMessage } from '../voiceSocket';
import { MIC_MSG } from '../micStatus';
import { fallBackToNormal, shouldFallBack } from '../voiceEngine';
import {
  AGENT_GONE_TEXT, AGENT_MISSING_TEXT, AgentWatch, contextMessage, mapAgentMessage, PhaseTracker, SESSION_END_INFO, sessionEndText,
  TtsFallback, type LiveEvent, type LivePhase, type VoiceContext,
} from './liveKitMessages';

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
const AGENT_WAIT_MS = 10_000;
/** Backups for the agent's own limits (120 s idle, 600 s total), a little later so the agent's come first. */
export const IDLE_BACKUP_MS = 150_000;
export const MAX_BACKUP_MS = 630_000;
const HEARD_MS = 3_000;
const NOTICE_MS = 7_000;
const ACTION_NOTICE_MS = 15_000;   // a notice with a button stays longer

/** action "tap_to_talk": the page shows a "Use tap-to-talk" button with the notice (no agent running). */
export interface LiveNotice { tone: 'error' | 'info'; text: string; action?: 'tap_to_talk' }
export interface LiveState {
  phase: LivePhase;
  notice: LiveNotice | null;               // why the session didn't start / ended (shown for a few seconds)
  heard: { id: string; text: string } | null; // the last words the mic picked up ("Heard: ..."), for 3 s
}

const IDLE_STATE: LiveState = { phase: 'idle', notice: null, heard: null };

/** The token route's refusals, in words. */
export function tokenErrorText(status: number): string {
  if (status === 401) return 'Your login has expired. Please log in again.';
  if (status === 403) return "LiveKit voice isn't enabled for this account.";
  if (status === 429) return 'Too many voice sessions. Try again in a minute.';
  if (status === 503) return "Voice isn't available right now.";
  return MIC_MSG.connect;
}

function withTimeout<T>(p: Promise<T>, ms: number): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout')), ms);
    p.then((v) => { clearTimeout(t); resolve(v); }, (e) => { clearTimeout(t); reject(e); });
  });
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

  // ---- the voiceSocket-like API MicButton uses ----
  onMessage(fn: (msg: VoiceServerMessage) => void): () => void {
    this.listeners.add(fn);
    return () => { this.listeners.delete(fn); };
  }

  private emit(msg: VoiceServerMessage) {
    this.listeners.forEach((fn) => fn(msg));
  }

  /** The Confirm card's Confirm (the agent forwards it; the reply is a confirm_result, as on /ws/voice).
   *  The conversation is the room and the open trip comes from voice_context, so the first and last arguments are
   *  only there to match voiceSocket.confirm. */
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
    this.clearNotice();
    this.tracker.reset();
    this.ttsFallback.reset();
    this.set({ phase: 'connecting', heard: null });
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) return this.fail(my, MIC_MSG.insecure);
    this.ensureAudioElement();

    let lk: LiveKitModule;
    try {
      lk = await loadLiveKit();
    } catch {
      return this.fallBack(my);   // the LiveKit code didn't download (network)
    }
    if (my !== this.session) return;

    // 1. The mic first: a denial (or no mic) never starts a LiveKit session.
    let mic: LocalAudioTrack;
    try {
      mic = await lk.createLocalAudioTrack({ echoCancellation: true, noiseSuppression: true, autoGainControl: true });
    } catch (err) {
      const name = (err as DOMException)?.name;
      return this.fail(my, name === 'NotAllowedError' || name === 'SecurityError' ? MIC_MSG.denied
        : name === 'NotFoundError' ? MIC_MSG.noMic : MIC_MSG.micFailed);
    }
    if (my !== this.session) { mic.stop(); return; }
    this.mic = mic;

    // 2. The token: login, the allowlist and the open trip's ownership are checked by the server.
    let token: { url: string; token: string };
    try {
      const tripId = this.contextSource?.().trip_id ?? null;
      let res = await this.requestToken(tripId);
      if (res.status === 404 && tripId) res = await this.requestToken(null);   // that trip isn't the user's: none
      // Step 10: refused (403: MIC_OPTION / not allowed) or unavailable (503): the normal mic for this page load.
      // 401 (login expired) and 429 (too many sessions, for a minute) keep their own message.
      if (shouldFallBack(res.status)) return this.fallBack(my);
      if (!res.ok) return this.fail(my, tokenErrorText(res.status));
      token = await res.json();
    } catch {
      return this.fallBack(my);   // network
    }
    if (my !== this.session) return;

    // 3. The room, then the mic, then wait for the agent.
    const room = new lk.Room();
    this.room = room;
    this.wire(lk, room, my);
    try {
      await withTimeout(room.connect(token.url, token.token), CONNECT_TIMEOUT_MS);
    } catch {
      return this.fallBack(my);   // LiveKit itself unreachable: the normal mic for this page load
    }
    if (my !== this.session) return;
    void room.startAudio().catch(() => {});   // the agent's voice (unlocked by this tap)
    try {
      await room.localParticipant.publishTrack(mic, { source: lk.Track.Source.Microphone });
    } catch {
      return this.fail(my, MIC_MSG.micFailed);
    }
    const agent = await this.waitForAgent(lk, room, AGENT_WAIT_MS);
    if (my !== this.session) return;
    if (!agent) {   // no agent worker: offer the push-to-talk mic for this page load
      if (my === this.session) this.stop(AGENT_MISSING_TEXT, 'error', 'tap_to_talk');
      return;
    }
    this.agentIdentity = agent;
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
        const events = mapAgentMessage(topic, raw);
        const heartbeat = events.length === 1 && events[0].kind === 'alive';
        this.agentWatch.heard(Date.now(), heartbeat);
        if (heartbeat) return;   // the agent is running; not user activity (the idle timer keeps counting)
        this.lastActivity = Date.now();
        events.forEach((ev) => this.handle(ev));
      })
      .on(E.TrackSubscribed, (track: RemoteTrack) => {
        if (track.kind === lk.Track.Kind.Audio && this.audioEl) track.attach(this.audioEl);
      })
      .on(E.TrackUnsubscribed, (track: RemoteTrack) => {
        if (track.kind === lk.Track.Kind.Audio) track.detach();
      })
      .on(E.ParticipantDisconnected, (p: RemoteParticipant) => {
        // Without a session_end first (that one stops the session itself): the agent crashed or was stopped.
        if (my === this.session && p.identity === this.agentIdentity) this.stop(AGENT_GONE_TEXT, 'error');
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
        this.reconnecting = true;
        this.refreshPhase();
      })
      .on(E.Reconnected, () => {
        if (my !== this.session) return;
        this.reconnecting = false;
        this.agentWatch.resumed(Date.now());
        this.pushContext(true);
        this.refreshPhase();
      })
      .on(E.Disconnected, () => {
        // Our own stop() has already bumped the session; anything else is a lost connection or a deleted room.
        if (my === this.session && this.state.phase !== 'idle') this.stop(MIC_MSG.lost, 'error');
      })
      .on(E.AudioPlaybackStatusChanged, () => {
        if (my !== this.session || room.canPlaybackAudio) return;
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
      this.stop(sessionEndText(ev.reason), SESSION_END_INFO.has(ev.reason) ? 'info' : 'error');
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
      this.stop(AGENT_GONE_TEXT, 'error');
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

  /** Step 10: LiveKit can't start (token 403 / 503 / network, or the room connect): end this attempt quietly and
   *  switch the page to the normal mic, which shows LIVE_FALLBACK_TEXT once. */
  private fallBack(my: number) {
    if (my !== this.session) return;
    this.stop();
    fallBackToNormal();
  }

  /** Ends the session: the mic stops, the room is left (the agent then clears the call's memory). */
  private stop(text?: string, tone: LiveNotice['tone'] = 'info', action?: LiveNotice['action']) {
    this.session++;
    if (this.tickTimer) clearInterval(this.tickTimer);
    if (this.heardTimer) clearTimeout(this.heardTimer);
    this.tickTimer = this.heardTimer = null;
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
    if (text) this.showNotice(text, tone, action);
  }

  private showNotice(text: string, tone: LiveNotice['tone'], action?: LiveNotice['action']) {
    if (this.noticeTimer) clearTimeout(this.noticeTimer);
    this.set({ notice: action ? { tone, text, action } : { tone, text } });
    this.noticeTimer = setTimeout(() => this.set({ notice: null }), action ? ACTION_NOTICE_MS : NOTICE_MS);
  }

  /** The "Use tap-to-talk" button was used: the notice goes (the mic button switches engine). */
  dismissNotice() {
    this.clearNotice();
  }

  private clearNotice() {
    if (this.noticeTimer) clearTimeout(this.noticeTimer);
    this.noticeTimer = null;
    if (this.state.notice) this.set({ notice: null });
  }
}

export const liveKitVoice = new LiveKitVoice();
export const LIVE_IDLE_STATE = IDLE_STATE;
