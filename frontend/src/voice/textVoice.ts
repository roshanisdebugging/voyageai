/**
 * Typed voice turns, for when the live mic can't be used (voiceEngine.ts decides). POST /api/voice/text/turn, /control
 * and /end (backend/routers/voice_text.py): the same brain as the LiveKit agent, for the logged-in user, text only.
 * A singleton with liveKitVoice's methods (onMessage, confirm, cancel, draftDone, close) that emits the same messages,
 * so MicButton's one handler runs ui_actions, the note and the Confirm card for both.
 */
import { getApiBaseUrl, getAuthHeaders, getDefaultFetchOptions } from '../config/apiConfig';
import { MIC_MSG } from './micStatus';
import { getVoiceLanguage } from './voiceLanguage';
import type { VoiceServerMessage } from './voiceMessages';

export const TEXT_TIMEOUT_MS = 30_000;
export const LOGIN_EXPIRED_TEXT = 'Your login has expired. Please log in again.';
/** A Confirm whose answer never came may still have run on the server: never "try again". */
export const CONFIRM_UNKNOWN_TEXT = 'No answer from the server. Check if the change was made before you try again.';

/** What is on screen (hints: the server ownership-checks the trip and checks the rest). */
export interface TextContext {
  screen: string;
  trip_id: string | null;
  location: { lat: number; lng: number; accuracy_m: number; at?: number } | null;
  screen_place: { place_id: string; name: string; address?: string } | null;
}

type Listener = (msg: VoiceServerMessage) => void;
type ReplyMessage = Extract<VoiceServerMessage, { type: 'reply' }>;
type TurnAnswer = { ok?: boolean; error?: string; message?: string; reply?: Omit<ReplyMessage, 'type' | 'turn_id'> };
type ControlAnswer = { result?: { ok?: boolean; reply_text?: string; ui_actions?: ReplyMessage['ui_actions'] } | null };

class TextVoice {
  private listeners = new Set<Listener>();
  private seq = 0;
  private inFlight: AbortController | null = null;
  private conversationId: string | null = null;   // set once a turn was sent: there is something to end

  onMessage(fn: Listener): () => void {
    this.listeners.add(fn);
    return () => { this.listeners.delete(fn); };
  }

  private emit(msg: VoiceServerMessage) {
    this.listeners.forEach((fn) => fn(msg));
  }

  private post(path: string, body: object, extra: RequestInit = {}): Promise<Response> {
    return fetch(`${getApiBaseUrl()}/api/voice/text/${path}`, {
      ...getDefaultFetchOptions(),
      method: 'POST',
      headers: { ...getAuthHeaders(), 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      ...extra,
    });
  }

  /** One typed turn; ends in a "reply" or an "error" message. False if it wasn't sent (empty, or one is running). */
  send(conversationId: string, text: string, context: TextContext): boolean {
    const words = text.trim();
    if (!words || this.inFlight) return false;
    this.conversationId = conversationId;
    void this.turn(conversationId, words, context);
    return true;
  }

  private async turn(conversationId: string, text: string, context: TextContext) {
    const turnId = `text-${++this.seq}`;
    const controller = new AbortController();
    this.inFlight = controller;
    const timer = setTimeout(() => controller.abort(), TEXT_TIMEOUT_MS);
    this.emit({ type: 'transcript', turn_id: turnId, text, language: null, duration_ms: 0, latency_ms: 0, truncated: false });
    let answer: VoiceServerMessage;
    try {
      const res = await this.post('turn', {
        conversation_id: conversationId, text, ...context, voice_language: getVoiceLanguage(),
      }, { signal: controller.signal });
      const body = (res.ok ? await res.json() : null) as TurnAnswer | null;
      answer = body?.ok && body.reply
        ? { ...body.reply, type: 'reply', turn_id: turnId }
        : { type: 'error', turn_id: turnId, code: body?.error ?? `http_${res.status}`,
            message: body?.message || (res.status === 401 ? LOGIN_EXPIRED_TEXT : MIC_MSG.connect) };
    } catch {
      answer = { type: 'error', turn_id: turnId, code: 'network', message: controller.signal.aborted ? MIC_MSG.noAnswer : MIC_MSG.connect };
    } finally {
      clearTimeout(timer);
    }
    if (this.inFlight !== controller) return;   // closed meanwhile: nobody is waiting for it
    this.inFlight = null;
    this.emit(answer);
  }

  confirm(conversationId: string, pendingId: string, tripId: string | null = null): boolean {
    void this.control(conversationId, 'confirm', pendingId, tripId);
    return true;
  }

  cancel(conversationId: string, pendingId: string): boolean {
    void this.control(conversationId, 'cancel', pendingId, null);
    return true;
  }

  /** The wizard created the trip: the voice draft can go. */
  draftDone(conversationId: string): boolean {
    if (!this.conversationId) return false;   // no typed turn: no draft
    void this.post('control', { conversation_id: conversationId, kind: 'draft_done' }).catch(() => {});
    return true;
  }

  private async control(conversationId: string, kind: 'confirm' | 'cancel', pendingId: string, tripId: string | null) {
    const failed = (reply_text: string): VoiceServerMessage => ({ type: 'confirm_result', pending_id: pendingId, ok: false, reply_text, ui_actions: [] });
    let answer: VoiceServerMessage;
    try {
      const res = await this.post('control', {
        conversation_id: conversationId, kind, pending_id: pendingId, trip_id: tripId, voice_language: getVoiceLanguage(),
      }, { signal: AbortSignal.timeout(TEXT_TIMEOUT_MS) });
      const result = res.ok ? ((await res.json()) as ControlAnswer).result : null;
      answer = result
        ? { type: 'confirm_result', pending_id: pendingId, ok: result.ok === true, reply_text: result.reply_text ?? '', ui_actions: result.ui_actions ?? [] }
        : failed(res.status === 401 ? LOGIN_EXPIRED_TEXT : res.ok ? '' : MIC_MSG.connect);
    } catch {
      answer = failed(CONFIRM_UNKNOWN_TEXT);
    }
    this.emit(answer);
  }

  /** The conversation is over (logout, back to the live mic): the server clears its memory and open questions. */
  close() {
    const running = this.inFlight;
    this.inFlight = null;
    running?.abort();
    const ended = this.conversationId;
    this.conversationId = null;
    if (ended) void this.post('end', { conversation_id: ended }, { keepalive: true }).catch(() => {});
  }
}

export const textVoice = new TextVoice();
