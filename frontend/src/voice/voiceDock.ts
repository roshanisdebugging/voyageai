import { useEffect, useSyncExternalStore } from 'react';

/**
 * Desktop: the Confirm card's own place in the assistant panel. The panel registers a slot; the mic (mounted above
 * the routes) renders its card into it, and says when a card is waiting so a folded panel can open for it.
 * With no slot (below 1024px, or no panel on screen) the card floats as before.
 */
interface VoiceDock { confirmSlot: HTMLElement | null; confirmPending: boolean }

let state: VoiceDock = { confirmSlot: null, confirmPending: false };
const listeners = new Set<() => void>();

function set(patch: Partial<VoiceDock>) {
  const next = { ...state, ...patch };
  if (next.confirmSlot === state.confirmSlot && next.confirmPending === state.confirmPending) return;
  state = next;
  listeners.forEach((l) => l());
}

const subscribe = (l: () => void) => {
  listeners.add(l);
  return () => { listeners.delete(l); };
};

/** The panel's ref callback. */
export const setConfirmSlot = (el: HTMLDivElement | null) => set({ confirmSlot: el });

export const useConfirmSlot = () => useSyncExternalStore(subscribe, () => state.confirmSlot);
export const useConfirmPending = () => useSyncExternalStore(subscribe, () => state.confirmPending);

/** The mic: true while a Confirm card is waiting for an answer. */
export function useReportConfirm(pending: boolean) {
  useEffect(() => {
    set({ confirmPending: pending });
    return () => set({ confirmPending: false });
  }, [pending]);
}
