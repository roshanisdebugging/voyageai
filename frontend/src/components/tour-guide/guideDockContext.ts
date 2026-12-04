import { createContext, useCallback, useContext } from 'react';

/** One Jarvis chat for the whole app: it renders into `host`, and the shell moves `host` into whichever slot shows it. */
export type GuideDock = {
  host: HTMLElement;
  /** True once the main shell has been on screen (so the chat never starts during login or onboarding). */
  shellSeen: boolean;
  markShellSeen: () => void;
  /** The mic slot inside the chat's composer (phone Guide screen). */
  composerMicSlot: HTMLDivElement | null;
  setComposerMicSlot: (el: HTMLDivElement | null) => void;
};

export const GuideDockContext = createContext<GuideDock | null>(null);

export const useGuideDock = (): GuideDock => {
  const dock = useContext(GuideDockContext);
  if (!dock) throw new Error('GuideDockProvider is missing');
  return dock;
};

/** Ref for the element that should show the chat. */
export const useGuideSlotRef = () => {
  const { host } = useGuideDock();
  return useCallback((el: HTMLDivElement | null) => { el?.appendChild(host); }, [host]);
};
