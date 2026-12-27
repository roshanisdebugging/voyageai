/**
 * What the voice strip shows: the last words heard and the action the reply took. Display only: it listens to the
 * same server messages MicButton does and never sends anything (tests/heardTurn.test.mjs).
 */
import type { VoiceServerMessage } from './voiceMessages';

export interface HeardTurn { turnId: string; text: string; action: string | null }

/** The strip after one message. A reply names the action of the turn it answers; other turns' replies are ignored. */
export function nextTurn(turn: HeardTurn | null, msg: VoiceServerMessage): HeardTurn | null {
  const m = msg as unknown as { type: string; turn_id?: string; ids?: unknown; text?: unknown; action?: unknown };
  if (m.type === 'transcript') {
    const text = typeof m.text === 'string' ? m.text.trim() : '';
    return text ? { turnId: m.turn_id ?? '', text, action: null } : turn;
  }
  if (m.type === 'reply' && turn) {
    const answered = m.turn_id === turn.turnId || (Array.isArray(m.ids) && m.ids.includes(turn.turnId));
    return answered && typeof m.action === 'string' && m.action ? { ...turn, action: m.action.slice(0, 60) } : turn;
  }
  return turn;
}

let current: HeardTurn | null = null;
const listeners = new Set<() => void>();
const set = (next: HeardTurn | null) => {
  if (next === current) return;
  current = next;
  listeners.forEach((l) => l());
};
export const subscribeTurn = (l: () => void) => {
  listeners.add(l);
  return () => { listeners.delete(l); };
};

export const recordTurn = (msg: VoiceServerMessage) => set(nextTurn(current, msg));
export const clearTurn = () => set(null);
export const heardTurn = () => current;
