/**
 * Which voice engine the real mic button uses (step 10: the mic switch):
 *   "websocket" ("normal"): push-to-talk over /ws/voice, as always.
 *   "livekit": an always-on LiveKit session (src/voice/livekit/liveKitVoice.ts).
 *
 * Chosen once after login, in this order (chooseEngine):
 *   1. localStorage "cruiser_voice_engine" = livekit / websocket / normal (a dev override for one browser; main.tsx
 *      keeps it through its storage wipe). The backend still decides: its token route refuses LiveKit unless
 *      MIC_OPTION=livekit and the user is allowed, and the page then falls back to normal.
 *   2. GET /api/voice/engine (backend MIC_OPTION + LIVEKIT_VOICE_ALLOWED_USERS + LiveKit configured). Any failure
 *      (network, timeout, 429, 5xx, a bad body) -> normal.
 *   3. Only when that route doesn't exist (404, an older backend): VITE_VOICE_ENGINE.
 *   4. normal.
 * Until the answer comes (at most ENGINE_WAIT_MS) the engine is null ("pending": MicButton draws no mic, so it never
 * switches engine in the middle of a recording).
 *
 * Then, for the rest of the page load: "Use tap-to-talk" (no agent running) or a LiveKit start that fails (token
 * 403 / 503 / network, or the room connect) switch to normal; a failure also leaves a short notice for the normal mic.
 */
export type VoiceEngine = 'websocket' | 'livekit';
/** What GET /api/voice/engine said: its answer, "failed" (any error) or "missing" (404: an older backend). */
export type ServerAnswer = 'livekit' | 'normal' | 'failed' | 'missing';

export const VOICE_ENGINE_KEY = 'cruiser_voice_engine';
export const ENGINE_WAIT_MS = 4_000;
export const LIVE_FALLBACK_TEXT = "Live voice isn't available, using tap-to-talk.";

const pick = (value: unknown): VoiceEngine | null =>
  value === 'livekit' ? 'livekit' : value === 'websocket' || value === 'normal' ? 'websocket' : null;

/** The browser override wins over the build setting; unknown values are ignored. */
export function resolveVoiceEngine(envValue: unknown, stored: unknown): VoiceEngine {
  return pick(stored) ?? pick(envValue) ?? 'websocket';
}

/** The order of precedence: the localStorage override, the server's answer, VITE_VOICE_ENGINE (only when the route
 *  is missing), normal. */
export function chooseEngine(stored: unknown, server: ServerAnswer, envValue: unknown): VoiceEngine {
  const own = pick(stored);
  if (own) return own;
  if (server === 'livekit') return 'livekit';
  if (server === 'missing') return pick(envValue) ?? 'websocket';
  return 'websocket';   // "normal", or the route failed
}

/** The HTTP answer -> ServerAnswer. Anything unexpected is "failed" (normal). */
export function readServerAnswer(status: number, body: unknown): ServerAnswer {
  if (status === 404) return 'missing';
  if (status !== 200 || !body || typeof body !== 'object') return 'failed';
  const engine = (body as { engine?: unknown }).engine;
  return engine === 'livekit' ? 'livekit' : engine === 'normal' ? 'normal' : 'failed';
}

function readStored(): string | null {
  try {
    return typeof window !== 'undefined' ? window.localStorage.getItem(VOICE_ENGINE_KEY) : null;
  } catch {
    return null;   // blocked storage: no override
  }
}

const envEngine = (): unknown => (import.meta as { env?: Record<string, unknown> }).env?.VITE_VOICE_ENGINE;

/** The build / browser setting alone (before step 10 this was the whole choice). */
export const VOICE_ENGINE: VoiceEngine = resolveVoiceEngine(envEngine(), readStored());

// ---- the store (MicButton reads it with useSyncExternalStore) ----
let chosen: VoiceEngine | null = null;     // null = pending
let loadedFor: string | null = null;       // the user the answer is for
let loadSeq = 0;
let fallback: VoiceEngine | null = null;   // "Use tap-to-talk" / a failed LiveKit start: normal until reload
let notice: string | null = null;          // the fallback's notice, shown once by the normal mic
const engineListeners = new Set<() => void>();
const notify = () => engineListeners.forEach((fn) => fn());

/** null while pending (no mic drawn). */
export function currentVoiceEngine(): VoiceEngine | null {
  return fallback ?? chosen;
}

export function subscribeVoiceEngine(fn: () => void): () => void {
  engineListeners.add(fn);
  return () => { engineListeners.delete(fn); };
}

/**
 * After login (MicButton): choose the engine for this user once. With a localStorage override the route isn't
 * asked. `ask` returns the route's answer; it is given at most `waitMs`, then "failed" (normal).
 */
export async function loadVoiceEngine(userKey: string, ask: () => Promise<ServerAnswer>, opts: {
  stored?: unknown; env?: unknown; waitMs?: number;
} = {}): Promise<VoiceEngine> {
  if (loadedFor === userKey && chosen) return chosen;
  loadedFor = userKey;
  const my = ++loadSeq;
  const stored = 'stored' in opts ? opts.stored : readStored();
  const env = 'env' in opts ? opts.env : envEngine();
  let answer: ServerAnswer = 'failed';
  if (!pick(stored)) {
    answer = await new Promise<ServerAnswer>((resolve) => {
      const timer = setTimeout(() => resolve('failed'), opts.waitMs ?? ENGINE_WAIT_MS);
      ask().then((a) => { clearTimeout(timer); resolve(a); }, () => { clearTimeout(timer); resolve('failed'); });
    });
  }
  const engine = chooseEngine(stored, answer, env);
  if (my === loadSeq && loadedFor === userKey) {   // a logout / another user in between: drop this answer
    chosen = engine;
    notify();
  }
  return engine;
}

/** Logout: forget the answer and any fallback (the next user is asked again). */
export function resetVoiceEngine(): void {
  loadSeq++;
  chosen = loadedFor = fallback = notice = null;
  notify();
}

/** "Use tap-to-talk" (the agent isn't running): normal until reload, no notice. */
export function switchToTapToTalk(): void {
  if (fallback === 'websocket') return;
  fallback = 'websocket';
  notify();
}

/** Token answers that switch the page to the normal mic: 403 (MIC_OPTION off / not allowed) and 503 (not configured,
 *  Redis down). 401 (login expired) and 429 (too many sessions, for a minute) don't. Network errors and a failed room
 *  connect fall back too (liveKitVoice handles those where they are caught). */
export function shouldFallBack(status: number): boolean {
  return status === 403 || status === 503;
}

/** A LiveKit start failed (token 403 / 503 / network, or the room connect): normal until reload, with a notice. */
export function fallBackToNormal(text: string = LIVE_FALLBACK_TEXT): void {
  notice = text;
  fallback = 'websocket';
  notify();
}

/** The notice to show once (the normal mic, when it mounts after a fallback). */
export function takeFallbackNotice(): string | null {
  const text = notice;
  notice = null;
  return text;
}
