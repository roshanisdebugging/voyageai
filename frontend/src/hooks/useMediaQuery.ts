import { useCallback, useSyncExternalStore } from 'react';

/** Tailwind's `lg`: from here up the app has its own desktop layout. */
export const DESKTOP_QUERY = '(min-width: 64rem)';
/** Wide enough for a third column of trip details next to the itinerary. */
export const WIDE_QUERY = '(min-width: 90rem)';

export function useMediaQuery(query: string): boolean {
  const subscribe = useCallback((onChange: () => void) => {
    const list = window.matchMedia(query);
    list.addEventListener('change', onChange);
    return () => list.removeEventListener('change', onChange);
  }, [query]);
  return useSyncExternalStore(subscribe, () => window.matchMedia(query).matches, () => false);
}
