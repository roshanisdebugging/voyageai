import React, { useEffect, useRef } from 'react';
import { Loader2, Mic, SendHorizontal, X } from 'lucide-react';

export interface TextBubble { tone: 'reply' | 'error' | 'info'; text: string }

const BUBBLE_TONE: Record<TextBubble['tone'], string> = {
  reply: 'bg-[#EEF3F0] text-[#1F2522] dark:bg-zinc-800 dark:text-zinc-100',
  error: 'bg-rose-50 text-rose-800 dark:bg-rose-950 dark:text-rose-200',
  info: 'bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-100',
};

/** The typed input MicButton opens when the live mic can't be used: the reply (or why) in a bubble, the Confirm card's
 *  own place, the input. State and sending are MicButton's. */
export const TextVoicePanel: React.FC<{
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  onClose: () => void;
  /** Set when the live mic failed on this page: the way back to it. */
  onRetryVoice?: () => void;
  busy: boolean;
  bubble: TextBubble | null;
  note?: React.ReactNode;
  confirmSlotRef: (el: HTMLElement | null) => void;
  /** Above the floating button (`bottom`); otherwise above the screen's own bottom bar. */
  floating: boolean;
  bottom?: string;
}> = ({ value, onChange, onSend, onClose, onRetryVoice, busy, bubble, note, confirmSlotRef, floating, bottom }) => {
  const inputRef = useRef<HTMLInputElement>(null);
  useEffect(() => { inputRef.current?.focus({ preventScroll: true }); }, []);
  return (
    <section
      aria-label="Type to the assistant"
      data-voice-text-panel
      onKeyDown={(e) => { if (e.key === 'Escape') onClose(); }}
      className={`fixed z-40 left-3 right-3 sm:left-auto sm:right-4 sm:w-[380px] rounded-2xl bg-white dark:bg-zinc-900 border border-[#D9DEDA] dark:border-zinc-700 shadow-2xl p-3 space-y-2.5 ${
        floating ? '' : 'bottom-[calc(var(--bottom-nav-h)+env(safe-area-inset-bottom,0px)+84px+var(--voice-strip-h,0px))] lg:bottom-[calc(96px+var(--voice-strip-h,0px))]'}`}
      style={floating ? { bottom } : undefined}
    >
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-xs font-bold text-[#5F6863] dark:text-zinc-400">Type your request</h2>
        <div className="flex items-center gap-1">
          {onRetryVoice && (
            <button type="button" onClick={onRetryVoice} className="min-h-9 px-2.5 rounded-full text-xs font-semibold text-[#355F58] dark:text-emerald-400 flex items-center gap-1 press-scale">
              <Mic className="size-3.5" aria-hidden="true" /> Back to the mic
            </button>
          )}
          <button type="button" onClick={onClose} aria-label="Close" className="size-9 rounded-full flex items-center justify-center text-[#5F6863] dark:text-zinc-400 press-scale">
            <X className="size-4" aria-hidden="true" />
          </button>
        </div>
      </div>
      <div aria-live="polite">
        {busy ? (
          <p className="flex items-center gap-2 px-3 py-2 text-sm text-[#5F6863] dark:text-zinc-400">
            <Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" /> Thinking...
          </p>
        ) : bubble && (
          <p data-voice-text-bubble={bubble.tone} className={`max-h-[30vh] overflow-y-auto rounded-2xl rounded-bl-md px-3 py-2 text-sm leading-relaxed whitespace-pre-line wrap-anywhere ${BUBBLE_TONE[bubble.tone]}`}>
            {bubble.text}
          </p>
        )}
        {!busy && note && <p className="px-3 pt-1 text-[11px] text-[#5F6863] dark:text-zinc-400">{note}</p>}
      </div>
      <div ref={confirmSlotRef} className="empty:hidden [&_[data-confirm-card]]:static [&_[data-confirm-card]]:w-full [&_[data-confirm-card]]:shadow-none" />
      <form className="flex items-center gap-2" onSubmit={(e) => { e.preventDefault(); if (!busy) onSend(); }}>
        <input
          ref={inputRef}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          maxLength={1000}
          enterKeyHint="send"
          autoComplete="off"
          aria-label="Your message"
          placeholder="Show my trips"
          className="min-w-0 flex-1 min-h-11 rounded-xl border border-[#D9DEDA] dark:border-zinc-700 bg-transparent px-3 text-base sm:text-sm text-[#1F2522] dark:text-zinc-100 placeholder:text-[#8A928D] outline-none focus-visible:border-[#355F58] dark:focus-visible:border-emerald-400"
        />
        <button
          type="submit"
          disabled={busy || !value.trim()}
          aria-label="Send"
          className="size-11 shrink-0 rounded-xl bg-[#355F58] dark:bg-emerald-600 text-white flex items-center justify-center press-scale disabled:opacity-50"
        >
          <SendHorizontal className="size-4" aria-hidden="true" />
        </button>
      </form>
    </section>
  );
};
