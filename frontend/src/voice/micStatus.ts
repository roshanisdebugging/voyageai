/**
 * What the mic's status pill says (MicButton.tsx). Pure, so it is unit-tested (tests/micStatus.test.mjs).
 * Every state has text, not only a colour, so the user can always tell whether the mic is on.
 */
export type MicStatusTone = 'starting' | 'listening' | 'processing' | 'speaking' | 'error' | 'info';
export interface MicStatus { tone: MicStatusTone; text: string }

export const MIC_MSG = {
  insecure: 'The mic needs https (or localhost).',
  denied: 'Allow mic permission: enable the mic for this site in your browser settings.',
  noMic: 'No microphone found on this device.',
  micFailed: "Couldn't start the mic. Please try again.",
  connect: "Couldn't connect to the voice server. Please try again.",
  lost: 'Lost connection to the voice server. Please try again.',
  noAnswer: 'No answer from the server. Please try again.',
} as const;

/** The live mic's pill; null when idle. While a session runs it always says the mic is on. */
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
