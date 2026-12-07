import { useCallback, useState } from 'react';

/** From this content width a desktop trip page gets its own right column. */
const TWO_COLUMNS_PX = 720;

export function useIsRoomy() {
  const [roomy, setRoomy] = useState(false);
  const ref = useCallback((el: HTMLDivElement | null) => {
    if (!el) return;
    const measure = () => setRoomy(el.clientWidth >= TWO_COLUMNS_PX);
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  return [ref, roomy] as const;
}
