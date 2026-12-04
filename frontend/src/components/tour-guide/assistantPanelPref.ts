import { useCallback, useState } from 'react';

/** Open or collapsed, remembered in this browser (main.tsx keeps this key on load, like the theme). */
export const ASSISTANT_PANEL_KEY = 'cruiser_assistant_panel';

export function useAssistantPanelOpen(): [boolean, (open: boolean) => void] {
  const [open, setOpen] = useState(() => {
    try { return window.localStorage.getItem(ASSISTANT_PANEL_KEY) !== 'closed'; } catch { return true; }
  });
  const save = useCallback((next: boolean) => {
    setOpen(next);
    try { window.localStorage.setItem(ASSISTANT_PANEL_KEY, next ? 'open' : 'closed'); } catch { /* private mode */ }
  }, []);
  return [open, save];
}
