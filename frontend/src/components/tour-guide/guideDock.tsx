import React, { useCallback, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../../auth/AuthContext';
import { DESKTOP_QUERY, useMediaQuery } from '../../hooks/useMediaQuery';
import { VoiceLanguageChip } from '../../voice/VoiceLanguageSelect';
import { TourGuidePage } from './TourGuidePage';
import { GuideDockContext, useGuideDock, useGuideSlotRef } from './guideDockContext';

const GUIDE_PATH = /^\/(?:guide|tour-guide)\/?$/i;

export const GuideDockProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [host] = useState(() => {
    const el = document.createElement('div');
    el.style.display = 'contents';
    return el;
  });
  const [shellSeen, setShellSeen] = useState(false);
  const markShellSeen = useCallback(() => setShellSeen(true), []);
  const [composerMicSlot, setComposerMicSlot] = useState<HTMLDivElement | null>(null);
  const value = useMemo(
    () => ({ host, shellSeen, markShellSeen, composerMicSlot, setComposerMicSlot }),
    [host, shellSeen, markShellSeen, composerMicSlot],
  );
  return <GuideDockContext.Provider value={value}>{children}</GuideDockContext.Provider>;
};

/**
 * The chat itself, mounted above the routes. On desktop it stays mounted across pages. On a phone it lives only on
 * the Guide screen, as before; after a resize from desktop it is kept until the next page change.
 */
export const GuideInstance: React.FC = () => {
  const { host, shellSeen, setComposerMicSlot } = useGuideDock();
  const { isAuthenticated, authUser } = useAuth();
  const { pathname } = useLocation();
  const isDesktop = useMediaQuery(DESKTOP_QUERY);
  const onGuide = GUIDE_PATH.test(pathname);

  const [keptPath, setKeptPath] = useState<string | null>(null);
  if (isDesktop && keptPath !== pathname) setKeptPath(pathname);
  else if (!isDesktop && keptPath !== null && keptPath !== pathname) setKeptPath(null);

  if (!isAuthenticated || !shellSeen || !(isDesktop || onGuide || keptPath === pathname)) return null;
  return createPortal(
    <TourGuidePage
      key={authUser?.id ?? 'guest'}
      micSlotRef={!isDesktop && onGuide ? setComposerMicSlot : undefined}
      docked={isDesktop}
    />,
    host,
  );
};

/** Where the chat shows. */
export const GuideSlot: React.FC = () => <div ref={useGuideSlotRef()} className="contents" />;

/** Desktop: the voice mic and the typed chat, side by side with every page (the whole width on the Guide screen). */
export const AssistantPanel: React.FC<{ fill: boolean; micSlotRef: (el: HTMLDivElement | null) => void }> = ({ fill, micSlotRef }) => (
  <section
    aria-label="Assistant"
    className={`flex min-h-0 min-w-0 flex-col gap-2 border-r border-[#D9DEDA] p-3 dark:border-zinc-800 ${
      fill ? 'flex-1' : 'w-[360px] shrink-0 min-[90rem]:w-[380px] min-[120rem]:w-[420px]'
    }`}
  >
    <div
      data-voice-dock
      className="flex w-full max-w-5xl mx-auto shrink-0 items-center gap-3 rounded-xl border border-[#D9DEDA] bg-white p-2 dark:border-zinc-700 dark:bg-zinc-900"
    >
      <div ref={micSlotRef} className="flex size-11 shrink-0 items-center justify-center" />
      <p className="min-w-0 flex-1 text-[11px] leading-snug text-[#5F6863] dark:text-zinc-400">
        <span className="block text-xs font-bold text-[#1F2522] dark:text-zinc-100">Voice</span>
        Spoken turns don't appear in the typed chat below.
      </p>
      <VoiceLanguageChip className="shrink-0" />
    </div>
    <GuideSlot />
  </section>
);
