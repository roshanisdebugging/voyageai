import { useCallback, useState } from 'react';
import { useMediaQuery } from '../../hooks/useMediaQuery';

/** Open or collapsed, remembered in this browser (main.tsx keeps these keys on load, like the theme). */
export const ASSISTANT_PANEL_KEY = 'cruiser_assistant_panel';
/** The separate choice for the itinerary on a narrower desktop. */
export const ITINERARY_PANEL_KEY = 'cruiser_assistant_panel_itinerary';
/** And for the map, which wants the width. */
export const MAP_PANEL_KEY = 'cruiser_assistant_panel_map';
/** Settings is a quiet page: the panel starts folded there too. */
export const SETTINGS_PANEL_KEY = 'cruiser_assistant_panel_settings';

/** Below this width an open panel leaves the itinerary no room for its right column. */
const NARROW_DESKTOP_QUERY = '(max-width: 1279.98px)';

function readOpen(key: string, fallback: boolean): boolean {
  try {
    const stored = window.localStorage.getItem(key);
    return stored === null ? fallback : stored !== 'closed';
  } catch { return fallback; }
}

/**
 * The panel starts open everywhere, except on the map, in Settings and on the itinerary below 1280px, where it starts
 * folded. Each of the four remembers what the user last chose there.
 */
export function useAssistantPanelOpen(isItinerary: boolean, isMap: boolean, isSettings: boolean): [boolean, (open: boolean) => void] {
  const narrow = useMediaQuery(NARROW_DESKTOP_QUERY);
  const [general, setGeneral] = useState(() => readOpen(ASSISTANT_PANEL_KEY, true));
  const [itinerary, setItinerary] = useState(() => readOpen(ITINERARY_PANEL_KEY, false));
  const [map, setMap] = useState(() => readOpen(MAP_PANEL_KEY, false));
  const [settings, setSettings] = useState(() => readOpen(SETTINGS_PANEL_KEY, false));
  const key = isMap ? MAP_PANEL_KEY : isSettings ? SETTINGS_PANEL_KEY : isItinerary && narrow ? ITINERARY_PANEL_KEY : ASSISTANT_PANEL_KEY;

  const save = useCallback((next: boolean) => {
    (key === MAP_PANEL_KEY ? setMap : key === SETTINGS_PANEL_KEY ? setSettings : key === ITINERARY_PANEL_KEY ? setItinerary : setGeneral)(next);
    try {
      window.localStorage.setItem(key, next ? 'open' : 'closed');
    } catch { /* private mode */ }
  }, [key]);

  return [key === MAP_PANEL_KEY ? map : key === SETTINGS_PANEL_KEY ? settings : key === ITINERARY_PANEL_KEY ? itinerary : general, save];
}
