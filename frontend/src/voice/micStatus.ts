/**
 * What the mic's status pill says (MicButton.tsx). Pure, so it is unit-tested (tests/micStatus.test.mjs).
 * Every state has text, not only a colour, so the user can always tell whether the mic is on.
 */
export type MicPhase = 'idle' | 'starting' | 'recording' | 'waiting' | 'speaking';
export type MicStatusTone = 'starting' | 'listening' | 'processing' | 'speaking' | 'error' | 'info'; // info: LiveKit only
export interface MicStatus { tone: MicStatusTone; text: string }

export const MIC_MSG = {
  insecure: 'The mic needs https (or localhost).',
  denied: 'Allow mic permission: enable the mic for this site in your browser settings.',
  noMic: 'No microphone found on this device.',
  micFailed: "Couldn't start the mic. Please try again.",
  connect: "Couldn't connect to the voice server. Please try again.",
  origin: "Voice isn't allowed from this address. Add it to the server's PUBLIC_URL.",
  lost: 'Lost connection to the voice server. Please try again.',
  noAnswer: 'No answer from the server. Please try again.',
} as const;

export type MicErrorKind = 'insecure' | 'denied' | 'noMic' | 'micFailed';

/** The pill for a phase; null when idle (nothing to show). */
export function micStatusFor(phase: MicPhase, remainingS: number): MicStatus | null {
  switch (phase) {
    case 'starting': return { tone: 'starting', text: 'Processing...' };
    case 'recording': return { tone: 'listening', text: `Listening... ${Math.max(0, Math.round(remainingS))}s` };
    case 'waiting': return { tone: 'processing', text: 'Thinking...' };
    case 'speaking': return { tone: 'speaking', text: 'Speaking...' };
    default: return null;
  }
}

/** The LiveKit engine's pill (voiceEngine.ts): while a session runs it always says the mic is on. */
export type LivePhase = 'idle' | 'connecting' | 'listening' | 'thinking' | 'speaking' | 'reconnecting';
export function liveStatusFor(phase: LivePhase): MicStatus | null {
  switch (phase) {
    case 'connecting': return { tone: 'starting', text: 'Connecting...' };
    case 'listening': return { tone: 'listening', text: 'Mic on · Listening' };
    case 'thinking': return { tone: 'processing', text: 'Mic on · Thinking...' };
    case 'speaking': return { tone: 'speaking', text: 'Mic on · Speaking...' };
    case 'reconnecting': return { tone: 'starting', text: 'Mic on · Reconnecting...' };
    default: return null;
  }
}

/** The message for a failed mic tap. A mic problem wins (the user has to fix it); otherwise the socket's. */
export function startErrorMessage(micErr: unknown, socketErr: unknown): string {
  if (micErr) {
    const kind = (micErr as { kind?: unknown })?.kind;
    if (kind === 'insecure' || kind === 'denied' || kind === 'noMic' || kind === 'micFailed') return MIC_MSG[kind];
    return MIC_MSG.micFailed;
  }
  if (socketErr) {
    // The server's own refusal (e.g. login expired, too many recordings) is kept; anything else is "couldn't connect".
    const msg = socketErr instanceof Error ? socketErr.message.trim() : '';
    return msg || MIC_MSG.connect;
  }
  return MIC_MSG.micFailed;
}
