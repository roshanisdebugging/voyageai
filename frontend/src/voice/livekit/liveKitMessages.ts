/**
 * The LiveKit agent's data messages (backend/livekit_voice/agent.py) -> the /ws/voice message types MicButton
 * already handles (voiceSocket.ts), plus the session's own events. Pure: unit-tested (tests/liveKitMessages.test.mjs).
 *
 *   topic "transcript"     {type: "transcript", id, results: {sarvam: {text, language, error, echo}, ...}}
 *   topic "reply"          {type: "reply_meta", id, ids?, reply_text, ui_actions, note, pending_confirmation, ...}
 *                          {type: "reply_audio", id, tts_ms, tts_error}   (audio starts on the agent's track)
 *                          {type: "reply_audio_done", id}                 (played out)
 *                          {type: "reply_audio_done", id, interrupted: true, played_ms, total_ms}
 *                                                                         (barge-in cut or dropped it: the same audio_end)
 *                          {type: "turn_skipped", id}                     (nothing usable heard: no reply)
 *                          {type: "error", id, stage: "brain", code, message?}
 *   topic "voice_control"  {type: "confirm_result", pending_id, ok, reply_text, ui_actions, request_id}
 *                          {type: "session_end", reason: "idle" | "max_length" | "rate_limited" | "demo_limit"
 *                                                     | "stt_down" | "backend_down" | "llm_down" | "stt_limit"}
 *                          {type: "alive", echo?}   (every 5 s: the agent is running; see AgentWatch)
 *
 * Echo mode (VOICE_ECHO_MODE=1, backend/livekit_voice/echo_session.py): no reply_meta / ui_actions / confirmations.
 *   topic "reply"          {type: "echo_reply", id, mode, text}   what the agent is about to say back (nothing to act on)
 *                          {type: "echo_timing", id, outcome, stt_ms, tts_first_ms, first_frame_ms, gaps, ...}
 *                          {type: "vad", state, id?}              (the test page's readout only)
 *   topic "voice_control"  {type: "agent_mode", echo, sample_rate, speak_guard, fixed_text}   once, at start
 *
 * Step 9 failures: the agent says a pre-made line itself (STT / backend / LLM failing) and ends the session with one
 * of the reasons above when a stage stays down. TTS failing is handled here: the reply's text is shown instead
 * (TtsFallback), with one notice after TTS_NOTICE_AFTER failures in a row, never an error toast per turn.
 */
import type { VoiceServerMessage } from '../voiceSocket';

export type LiveEvent =
  | { kind: 'server'; msg: VoiceServerMessage }      // to MicButton's existing handler
  | { kind: 'heard'; id: string; text: string }       // the user's words (the "Heard:" line; thinking starts)
  | { kind: 'replied'; ids: string[]; speaks: boolean; text: string } // the brain answered these utterances
  | { kind: 'tts_failed'; id: string }                // the reply's voice failed (the text is shown instead)
  | { kind: 'audio_start'; id: string }
  | { kind: 'audio_end'; id: string }                  // played out, or TTS failed
  | { kind: 'turn_end'; id: string }                   // no reply comes for it (skipped / brain error)
  | { kind: 'session_end'; reason: string }
  | { kind: 'agent_mode'; echo: string | null }        // echo mode: which one the agent runs
  | { kind: 'alive'; echo?: string };                  // the agent's heartbeat (not user activity); echo: its mode

const TOPICS = new Set(['transcript', 'reply', 'voice_control']);
const str = (v: unknown, max: number): string => (typeof v === 'string' ? v.slice(0, max) : '');

/** Text shown for each way the agent can end the session. */
export const SESSION_END_TEXT: Record<string, string> = {
  idle: 'Mic turned off after 2 minutes of silence.',
  max_length: 'Mic turned off: the 10-minute voice session limit was reached.',
  rate_limited: 'Mic turned off: too many voice requests. Try again in a minute.',
  demo_limit: "Mic turned off: today's demo voice limit is used up.",
  stt_down: "Mic turned off: speech recognition isn't working right now. Please try again later.",
  backend_down: "Mic turned off: Cruiser can't be reached right now. Please try again later.",
  llm_down: "Mic turned off: Cruiser can't answer right now. Please try again later.",
  stt_limit: 'Mic turned off: this voice session reached its limit. Please start again in a minute.',
};
/** Reasons shown as calm info (the rest are errors). */
export const SESSION_END_INFO = new Set(['idle', 'max_length']);
/** The agent left without a session_end (crashed, killed, lost): the error the page shows. */
export const AGENT_GONE_TEXT = 'Voice stopped. Tap to try again.';
/** No agent joined within the wait: the notice, with a button to switch this page load to tap-to-talk. */
export const AGENT_MISSING_TEXT = "The voice assistant isn't running right now.";
export const TAP_TO_TALK_LABEL = 'Use tap-to-talk';
export const TTS_NOTICE_TEXT = 'Voice replies unavailable, showing text';
export const TTS_NOTICE_AFTER = 2;
export const sessionEndText = (reason: string): string =>
  SESSION_END_TEXT[reason] ?? 'The voice session ended.';

/** One agent message -> the events it means (empty: ignored). `raw` is the parsed JSON. */
export function mapAgentMessage(topic: string | undefined, raw: unknown): LiveEvent[] {
  if (!topic || !TOPICS.has(topic) || !raw || typeof raw !== 'object') return [];
  const m = raw as Record<string, unknown>;
  const id = str(m.id, 80);
  switch (m.type) {
    case 'transcript': {
      if (topic !== 'transcript' || !id) return [];
      const sarvam = ((m.results as Record<string, unknown> | undefined)?.sarvam ?? {}) as Record<string, unknown>;
      const text = sarvam.error || sarvam.echo ? '' : str(sarvam.text, 500).trim();
      const language = typeof sarvam.language === 'string' ? sarvam.language : null;
      const out: LiveEvent[] = [{
        kind: 'server',
        msg: { type: 'transcript', turn_id: id, text, language, duration_ms: 0, latency_ms: 0, truncated: false },
      }];
      if (text) out.push({ kind: 'heard', id, text });
      return out;
    }
    case 'reply_meta': {
      if (topic !== 'reply' || !id) return [];
      const ids = Array.isArray(m.ids) ? m.ids.filter((x): x is string => typeof x === 'string') : [id];
      const replyText = str(m.reply_text, 2000);
      // The same fields as /ws/voice's "reply"; the audio comes on the LiveKit track instead of base64.
      const msg = {
        ...(m as object),
        type: 'reply',
        turn_id: id,
        reply_text: replyText,
        reply_audio_base64: null,
        mime: 'audio/wav',
        tts_ms: 0,
      } as unknown as VoiceServerMessage;
      return [{ kind: 'server', msg }, { kind: 'replied', ids: ids.length ? ids : [id], speaks: !!replyText.trim(), text: replyText }];
    }
    case 'reply_audio': {
      if (topic !== 'reply' || !id) return [];
      const err = typeof m.tts_error === 'string' && m.tts_error ? m.tts_error : null;
      if (!err) return [{ kind: 'audio_start', id }];
      // A setting (TTS off / nothing to say) is not a failure, as in MicButton's /ws/voice path. A real failure shows
      // the reply's text (TtsFallback), not an error toast.
      if (err === 'tts_disabled' || err === 'empty_text') return [{ kind: 'audio_end', id }];
      return [{ kind: 'tts_failed', id }, { kind: 'audio_end', id }];
    }
    case 'reply_audio_done':
      return topic === 'reply' && id ? [{ kind: 'audio_end', id }] : [];
    case 'turn_skipped':
      return topic === 'reply' && id ? [{ kind: 'turn_end', id }] : [];
    case 'error': {
      if (topic !== 'reply') return [];
      const code = str(m.code, 60) || 'brain_failed';
      const message = str(m.message, 200) || 'Something went wrong. Please try again.';
      return [
        { kind: 'server', msg: { type: 'error', code, message, turn_id: id || undefined } },
        ...(id ? [{ kind: 'turn_end', id } as LiveEvent] : []),
      ];
    }
    case 'confirm_result': {
      if (topic !== 'voice_control') return [];
      return [{
        kind: 'server',
        msg: {
          type: 'confirm_result',
          pending_id: typeof m.pending_id === 'string' ? m.pending_id : null,
          ok: m.ok === true,
          reply_text: str(m.reply_text, 2000),
          ui_actions: Array.isArray(m.ui_actions) ? (m.ui_actions as Array<{ type: string }>) : [],
        },
      }];
    }
    case 'session_end':
      return topic === 'voice_control' ? [{ kind: 'session_end', reason: str(m.reason, 40) }] : [];
    case 'alive': {
      if (topic !== 'voice_control') return [];
      const echo = str(m.echo, 20);
      return [echo ? { kind: 'alive', echo } : { kind: 'alive' }];
    }
    case 'agent_mode':
      return topic === 'voice_control' ? [{ kind: 'agent_mode', echo: str(m.echo, 20) || null }] : [];
    case 'echo_reply': {
      // Echo mode: the reply the page would otherwise get from reply_meta, minus anything to act on.
      if (topic !== 'reply' || !id) return [];
      const text = str(m.text, 2000);
      return [{ kind: 'replied', ids: [id], speaks: !!text.trim(), text }];
    }
    case 'echo_timing': {
      // A turn that will never play (empty transcript, STT error, cap): stop waiting for it.
      if (topic !== 'reply' || !id || m.outcome === 'spoken' || m.outcome === undefined) return [];
      return [{ kind: 'turn_end', id }, { kind: 'audio_end', id }];
    }
    default:
      return [];
  }
}

export type { LivePhase } from '../micStatus';

/** No message from an agent that sends heartbeats (every 5 s) for this long: it is gone (crashed / stopped). */
export const AGENT_SILENT_MS = 15_000;

/**
 * The dead-agent check. LiveKit can take long (or never) to report an agent process that died as gone; the agent's
 * heartbeat makes it certain. Only armed once a heartbeat has arrived (an older agent without them is never judged),
 * and never while our own connection is reconnecting (nothing can arrive then).
 */
export class AgentWatch {
  private last = 0;
  private armed = false;

  /** The session became live: start the clock, not armed until the first heartbeat. */
  reset(now: number): void {
    this.last = now;
    this.armed = false;
  }

  /** Any agent message; a heartbeat also arms the check. */
  heard(now: number, heartbeat: boolean): void {
    this.last = now;
    if (heartbeat) this.armed = true;
  }

  /** Our connection came back: give the agent a full window again. */
  resumed(now: number): void {
    this.last = now;
  }

  gone(now: number, reconnecting: boolean): boolean {
    return this.armed && !reconnecting && now - this.last > AGENT_SILENT_MS;
  }
}

/**
 * TTS failing: each failed reply's text is shown instead (show), and once per session, after TTS_NOTICE_AFTER failures
 * in a row, the notice. A reply that plays resets the count.
 */
export class TtsFallback {
  private texts = new Map<string, string>();   // reply id -> its text (the last 20)
  private streak = 0;
  private noticed = false;

  apply(ev: LiveEvent): { show: string; notice: string | null } | null {
    if (ev.kind === 'replied') {
      const id = ev.ids[ev.ids.length - 1];
      this.texts.set(id, ev.text);
      if (this.texts.size > 20) this.texts.delete(this.texts.keys().next().value as string);
    } else if (ev.kind === 'audio_start') {
      this.streak = 0;
      this.texts.delete(ev.id);
    } else if (ev.kind === 'tts_failed') {
      this.streak += 1;
      const text = (this.texts.get(ev.id) ?? '').trim();
      this.texts.delete(ev.id);
      const notice = !this.noticed && this.streak >= TTS_NOTICE_AFTER ? TTS_NOTICE_TEXT : null;
      if (notice) this.noticed = true;
      if (text || notice) return { show: text, notice };
    }
    return null;
  }

  reset(): void {
    this.texts.clear();
    this.streak = 0;
    this.noticed = false;
  }
}

/** Max time an utterance may wait for its reply / audio before it stops counting (a lost message never sticks). */
export const STUCK_MS = 45_000;

/**
 * Which of listening / thinking / speaking a live session shows, from the events above.
 * thinking: an utterance was heard and its reply (or its reply's audio) hasn't come yet; speaking: audio playing.
 */
export class PhaseTracker {
  private waiting = new Map<string, number>(); // utterance id -> since (no reply yet)
  private toSpeak = new Map<string, number>(); // reply id -> since (reply came, audio not started)
  private playing = new Map<string, number>(); // reply id -> since

  apply(ev: LiveEvent, now: number): void {
    if (ev.kind === 'heard') this.waiting.set(ev.id, now);
    else if (ev.kind === 'replied') {
      ev.ids.forEach((i) => this.waiting.delete(i));
      if (ev.speaks) this.toSpeak.set(ev.ids[ev.ids.length - 1], now);
    } else if (ev.kind === 'audio_start') {
      this.toSpeak.delete(ev.id);
      this.playing.set(ev.id, now);
    } else if (ev.kind === 'audio_end') {
      this.toSpeak.delete(ev.id);
      this.playing.delete(ev.id);
    } else if (ev.kind === 'turn_end') this.waiting.delete(ev.id);
  }

  /** Drops entries older than STUCK_MS (playing gets twice that: long replies). */
  sweep(now: number): void {
    for (const [map, limit] of [[this.waiting, STUCK_MS], [this.toSpeak, STUCK_MS], [this.playing, 2 * STUCK_MS]] as const) {
      for (const [k, since] of map) if (now - since > limit) map.delete(k);
    }
  }

  busy(): boolean {
    return this.waiting.size + this.toSpeak.size + this.playing.size > 0;
  }

  phase(): 'listening' | 'thinking' | 'speaking' {
    if (this.playing.size) return 'speaking';
    if (this.waiting.size || this.toSpeak.size) return 'thinking';
    return 'listening';
  }

  reset(): void {
    this.waiting.clear();
    this.toSpeak.clear();
    this.playing.clear();
  }
}

/** The voice_context message (hints only: the backend ownership-checks the trip and checks the rest). */
export interface VoiceContext {
  screen: string;
  trip_id: string | null;
  location: { lat: number; lng: number; accuracy_m: number; at?: number } | null;
  screen_place: { place_id: string; name: string; address?: string } | null;
  voice_language: string;
}

/** Rounded as /ws/voice's start (5 decimals, whole metres); missing / non-finite -> null. */
export function roundLocation(loc: { lat: number; lng: number; accuracy_m: number; updatedAt?: number } | null | undefined) {
  if (!loc || ![loc.lat, loc.lng, loc.accuracy_m].every(Number.isFinite)) return null;
  return { lat: Math.round(loc.lat * 1e5) / 1e5, lng: Math.round(loc.lng * 1e5) / 1e5, accuracy_m: Math.round(loc.accuracy_m),
    ...(Number.isFinite(loc.updatedAt) ? { at: loc.updatedAt } : {}) }; // when the device read it
}

export function contextMessage(ctx: VoiceContext): string {
  return JSON.stringify({ type: 'voice_context', ...ctx });
}
