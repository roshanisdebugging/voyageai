/**
 * What the mic's status pill says (MicButton.tsx). Pure, so it is unit-tested (tests/micStatus.test.mjs).
 * Every state has text, not only a colour, so the user can always tell whether the mic is on.
 */
export type MicPhase = 'idle' | 'starting' | 'recording' | 'waiting' | 'speaking';
export type MicStatusTone = 'starting' | 'listening' | 'processing' | 'speaking' | 'error';
export interface MicStatus { tone: MicStatusTone; text: string }

export const MIC_MSG = {
  insecure: 'Mic ke liye https chahiye (ya localhost).',
  denied: 'Mic ki permission do: browser settings mein is site ke liye mic allow karein.',
  noMic: 'Is device par mic nahi mila.',
  micFailed: 'Mic shuru nahi ho paya. Dobara try karein.',
  connect: 'Voice server se connect nahi ho paya. Dobara try karein.',
  origin: 'Voice is address se allowed nahi hai. Server ke PUBLIC_URL mein yeh address daalein.',
  lost: 'Voice server se connection toot gaya. Dobara try karein.',
  noAnswer: 'Server se jawab nahi aaya. Dobara try karein.',
} as const;

export type MicErrorKind = 'insecure' | 'denied' | 'noMic' | 'micFailed';

/** The pill for a phase; null when idle (nothing to show). */
export function micStatusFor(phase: MicPhase, remainingS: number): MicStatus | null {
  switch (phase) {
    case 'starting': return { tone: 'starting', text: 'Mic shuru ho raha hai...' };
    case 'recording': return { tone: 'listening', text: `Sun raha hoon... ${Math.max(0, Math.round(remainingS))}s` };
    case 'waiting': return { tone: 'processing', text: 'Soch raha hoon...' };
    case 'speaking': return { tone: 'speaking', text: 'Bol raha hoon...' };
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
