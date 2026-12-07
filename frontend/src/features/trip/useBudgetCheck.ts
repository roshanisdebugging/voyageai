/**
 * Live "is this budget realistic?" check for the trip wizard (POST /api/budget/check, the server's budget_guard).
 * Debounced; a newer amount always wins over an older answer. Fails open (null): the server checks again when the
 * trip is created, so a network hiccup never blocks the wizard.
 */
import { useEffect, useRef, useState } from 'react';
import { fetchWithAuth, getApiBaseUrl } from '../../config/apiConfig';
import type { BudgetCheck, DestinationReference } from './types';

const DEBOUNCE_MS = 350;

const coords = (p?: DestinationReference | null) =>
  p && typeof p.latitude === 'number' && typeof p.longitude === 'number'
    ? { latitude: p.latitude, longitude: p.longitude }
    : null;

export function useBudgetCheck(amount: number, days: number, adults: number, children: number,
                               origin?: DestinationReference | null,
                               destination?: DestinationReference | null): BudgetCheck | null {
  const [check, setCheck] = useState<BudgetCheck | null>(null);
  const seq = useRef(0);
  const o = coords(origin);
  const d = coords(destination);
  const key = JSON.stringify([amount, days, adults, children, o, d]);

  useEffect(() => {
    const mine = ++seq.current;
    if (!(amount > 0)) { setCheck(null); return; }
    const timer = setTimeout(async () => {
      try {
        const res = await fetchWithAuth(`${getApiBaseUrl()}/api/budget/check`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ amount, days, adults, children, origin: o, destination: d }),
        });
        const body = res.ok ? ((await res.json()) as BudgetCheck) : null;
        if (mine === seq.current) setCheck(body);
      } catch {
        if (mine === seq.current) setCheck(null);
      }
    }, DEBOUNCE_MS);
    return () => clearTimeout(timer);
    // key holds every input (the coordinate objects are rebuilt each render)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  return check;
}
