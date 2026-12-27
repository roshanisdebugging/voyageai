/** What a voice engine (livekit/liveKitVoice.ts or textVoice.ts) tells MicButton's one handler (backend/voice/messages.py). */
export type VoiceServerMessage =
  | {
      type: 'transcript';
      turn_id: string;
      text: string;
      language: string | null;
      duration_ms: number;
      latency_ms: number;
      truncated: boolean;
    }
  | {
      type: 'reply';
      turn_id: string;
      reply_text: string;
      reply_audio_base64?: string | null;
      mime?: string;
      tts_ms?: number;
      ui_actions?: Array<{ type: string; to?: string; [key: string]: unknown }>;
      action?: string; // navigate:<page> | map_focus | where | answer | weather | decline | unclear | list_trips | open_trip | reply | error
      llm_ms?: number;
      tool_ms?: number;
      /** Small on-screen text, never spoken (e.g. "Details badal sakti hain."). */
      note?: string | null;
      /** "Google Maps" when the note is Google Maps content (attribution shown with it). */
      note_attribution?: string;
      /** Step 4/5/6: show the Confirm card (title: e.g. "Add this expense?"). */
      pending_confirmation?: { id: string; summary: string; title?: string } | null;
      /** Only when something failed: why (codes / HTTP status / class names, never the user's words),
       *  e.g. "llm_transient_twice" + "HTTP 500, model=..., attempt 2 of 2". */
      error_code?: string;
      error_detail?: string;
      /** Why the spoken reply couldn't be made, e.g. "sarvam: http_429 insufficient_quota_error". */
      tts_error?: string;
    }
  | {
      type: 'confirm_result';
      pending_id: string | null;
      ok: boolean;
      reply_text: string;
      ui_actions?: Array<{ type: string; [key: string]: unknown }>;
    }
  | { type: 'error'; code: string; message: string; turn_id?: string; detail?: string }
  /** LiveKit engine only: text to show for a moment (a reply whose voice failed, and the one-time notice). */
  | { type: 'live_info'; text: string };
