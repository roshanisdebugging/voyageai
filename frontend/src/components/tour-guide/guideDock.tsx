import React, { useCallback, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../../auth/AuthContext';
import { DESKTOP_QUERY, useMediaQuery } from '../../hooks/useMediaQuery';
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
