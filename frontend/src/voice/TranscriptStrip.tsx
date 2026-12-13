/**
 * The strip pinned at the bottom: "what was heard -> action". Tap to collapse, tap the chip to bring it back.
 * VITE_VOICE_STRIP=false turns it off. It publishes its height as --voice-strip-h, so the itinerary's budget bar and
 * the floating mic move up instead of being covered.
 */
import React, { useCallback, useState, useSyncExternalStore } from 'react';
import { ChevronDown, MessageSquareText } from 'lucide-react';
import { heardTurn, subscribeTurn } from './heardTurn';

const OFF = import.meta.env.VITE_VOICE_STRIP === 'false';

/** Sets --voice-strip-h while the element is on the page (the gap above it included). */
const measure = (el: HTMLElement | null) => {
  if (!el) return;
  const root = document.documentElement.style;
  const observer = new ResizeObserver(() => root.setProperty('--voice-strip-h', `${el.offsetHeight + 8}px`));
  observer.observe(el);
  return () => {
    observer.disconnect();
    root.removeProperty('--voice-strip-h');
  };
};

/** `lift`: what sits under the strip on this screen below 1024px (desktop has nothing there). */
export const TranscriptStrip: React.FC<{ lift: string }> = ({ lift }) => {
  const turn = useSyncExternalStore(subscribeTurn, heardTurn);
  const [collapsed, setCollapsed] = useState(false);
  const toggle = useCallback(() => setCollapsed((c) => !c), []);
  if (OFF || !turn) return null;
  return (
    <button
      ref={measure}
      type="button"
      data-voice-strip
      onClick={toggle}
      aria-expanded={!collapsed}
      aria-label={collapsed ? 'Show what was heard' : undefined}
      title={collapsed ? 'Show what was heard' : 'Hide'}
      className={`fixed bottom-(--strip-lift) lg:bottom-4 z-40 flex items-center gap-2 rounded-xl bg-[#1F2522] text-white text-[11px] shadow-lg text-left ${
        collapsed ? 'left-2 size-9 justify-center' : 'left-1/2 -translate-x-1/2 w-[min(94vw,34rem)] min-h-[36px] px-3 py-1.5'}`}
      style={{ '--strip-lift': lift } as React.CSSProperties}
    >
      {collapsed ? <MessageSquareText className="size-4" aria-hidden="true" /> : (
        <>
          <span className="min-w-0 flex-1 line-clamp-2 wrap-anywhere">“{turn.text}”</span>
          <span className="shrink-0 max-w-[45%] truncate font-mono font-semibold text-emerald-300">{turn.action ?? '…'}</span>
          <ChevronDown className="size-3.5 shrink-0 opacity-70" aria-hidden="true" />
        </>
      )}
    </button>
  );
};
