/**
 * How the user talks to the assistant (step 10: the mic switch):
 *   "livekit": an always-on LiveKit session (src/voice/livekit/liveKitVoice.ts).
 *   "text": typed turns with text replies (src/voice/textVoice.ts), whenever LiveKit can't be used.
 *
 * Chosen once after login, in this order (chooseEngine):
 *   1. localStorage "cruiser_voice_engine" = livekit / text (a dev override for one browser; main.tsx keeps it through
 *      its storage wipe; the older values "websocket" and "normal" mean text). The backend still decides: its token
 *      route refuses LiveKit unless MIC_OPTION=livekit and the user is allowed, and the page then falls back to text.
 *   2. GET /api/voice/engine (backend MIC_OPTION + LIVEKIT_VOICE_ALLOWED_USERS + LiveKit configured). Any failure
 *      (network, timeout, 429, 5xx, a bad body) -> text.
 *   3. Only when that route doesn't exist (404, an older backend): VITE_VOICE_ENGINE.
 *   4. text.
 * Until the answer comes (at most ENGINE_WAIT_MS) the engine is null ("pending": MicButton draws nothing).
 *
 * After that, a LiveKit session that can't start or breaks switches the page to text with the reason
 * (fallBackToText); "Back to the mic" (retryLiveVoice) undoes it.
 */
export type VoiceEngine = 'text' | 'livekit';
/** What GET /api/voice/engine said: its answer, "failed" (any error) or "missing" (404: an older backend). */
export type ServerAnswer = 'livekit' | 'normal' | 'failed' | 'missing';

export const VOICE_ENGINE_KEY = 'cruiser_voice_engine';
export const ENGINE_WAIT_MS = 4_000;
export const LIVE_FALLBACK_TEXT = "Live voice isn't available. You can type instead.";

const pick = (value: unknown): VoiceEngine | null =>
  value === 'livekit' ? 'livekit' : value === 'text' || value === 'websocket' || value === 'normal' ? 'text' : null;

/** The browser override wins over the build setting; unknown values are ignored. */
export function resolveVoiceEngine(envValue: unknown, stored: unknown): VoiceEngine {
  return pick(stored) ?? pick(envValue) ?? 'text';
}

/** The order of precedence: the localStorage override, the server's answer, VITE_VOICE_ENGINE (only when the route
 *  is missing), text. */
export function chooseEngine(stored: unknown, server: ServerAnswer, envValue: unknown): VoiceEngine {
  const own = pick(stored);
  if (own) return own;
  if (server === 'livekit') return 'livekit';
  if (server === 'missing') return pick(envValue) ?? 'text';
  return 'text';   // "normal", or the route failed
}

/** The HTTP answer -> ServerAnswer. Anything unexpected is "failed" (text). */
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
let fallback: VoiceEngine | null = null;   // LiveKit failed: text until reload or retryLiveVoice
let notice: string | null = null;          // why, shown once by the text input
const engineListeners = new Set<() => void>();
const notify = () => engineListeners.forEach((fn) => fn());

/** null while pending (nothing drawn). */
export function currentVoiceEngine(): VoiceEngine | null {
  return fallback ?? chosen;
}

export function subscribeVoiceEngine(fn: () => void): () => void {
  engineListeners.add(fn);
  return () => { engineListeners.delete(fn); };
}

/**
 * After login (MicButton): choose the engine for this user once. With a localStorage override the route isn't
 * asked. `ask` returns the route's answer; it is given at most `waitMs`, then "failed" (text).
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

/** Token answers that switch the page to text: every refusal (403 MIC_OPTION off / not allowed, 429 too many sessions,
 *  503 not configured / Redis down, 5xx...) except 401: the login expired, so typing would be refused too. */
export function shouldFallBack(status: number): boolean {
  return status >= 400 && status !== 401;
}

/** LiveKit can't start, or its session broke: typing until reload (or retryLiveVoice), with the reason. */
export function fallBackToText(text: string = LIVE_FALLBACK_TEXT): void {
  notice = text;
  fallback = 'text';
  notify();
}

/** The live mic was this user's engine and failed: the text input offers the way back. */
export function canRetryLiveVoice(): boolean {
  return fallback === 'text' && chosen === 'livekit';
}

export function retryLiveVoice(): void {
  if (!canRetryLiveVoice()) return;
  fallback = notice = null;
  notify();
}

/** The notice to show once (the text input, when it mounts after a fallback). */
export function takeFallbackNotice(): string | null {
  const text = notice;
  notice = null;
  return text;
}
