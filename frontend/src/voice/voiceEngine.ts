/**
 * Which voice engine the real mic button uses, fixed for the page load:
 *   "websocket" (default): push-to-talk over /ws/voice, as always.
 *   "livekit": an always-on LiveKit session (src/voice/livekit/liveKitVoice.ts); the backend allows it only for the
 *              user ids in LIVEKIT_VOICE_ALLOWED_USERS, so for anyone else the tap just shows "not enabled".
 * Set by VITE_VOICE_ENGINE (frontend/.env, read at build / dev-server start), overridden per browser by the
 * localStorage key below (main.tsx keeps it through its storage wipe). Anything else means "websocket".
 * To switch one browser: localStorage.setItem('cruiser_voice_engine', 'livekit') in the console, then reload;
 * removeItem(...) to go back.
 */
export type VoiceEngine = 'websocket' | 'livekit';

export const VOICE_ENGINE_KEY = 'cruiser_voice_engine';

const pick = (value: unknown): VoiceEngine | null =>
  value === 'livekit' ? 'livekit' : value === 'websocket' ? 'websocket' : null;

/** The browser override wins over the build setting; unknown values are ignored. */
export function resolveVoiceEngine(envValue: unknown, stored: unknown): VoiceEngine {
  return pick(stored) ?? pick(envValue) ?? 'websocket';
}

function readEngine(): VoiceEngine {
  let stored: string | null = null;
  try {
    stored = typeof window !== 'undefined' ? window.localStorage.getItem(VOICE_ENGINE_KEY) : null;
  } catch {
    /* blocked storage: the build setting decides */
  }
  const env = (import.meta as { env?: Record<string, unknown> }).env;
  return resolveVoiceEngine(env?.VITE_VOICE_ENGINE, stored);
}

export const VOICE_ENGINE: VoiceEngine = readEngine();

/**
 * Step 9: "Use tap-to-talk" (offered when the LiveKit agent isn't running) switches the mic to the websocket engine
 * until the page is reloaded. Kept in memory only: the next load tries the configured engine again.
 */
let override: VoiceEngine | null = null;
const engineListeners = new Set<() => void>();

export function currentVoiceEngine(): VoiceEngine {
  return override ?? VOICE_ENGINE;
}

export function switchToTapToTalk(): void {
  if (override === 'websocket') return;
  override = 'websocket';
  engineListeners.forEach((fn) => fn());
}

export function subscribeVoiceEngine(fn: () => void): () => void {
  engineListeners.add(fn);
  return () => { engineListeners.delete(fn); };
}
