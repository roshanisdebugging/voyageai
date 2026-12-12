/** Alternatives / swap / undo: the three API calls and a tiny shared store (the sheet, the budget bar and the strip). */
import { useSyncExternalStore } from 'react';
import { getApiBaseUrl, fetchWithAuth } from '../../config/apiConfig';
import type { SwapAlternatives, SwapResult, SwapWarning } from './swapLogic';

export class SwapApiError extends Error {
  status: number;
  code?: string;
  constructor(message: string, status: number, code?: string) { super(message); this.status = status; this.code = code; }
}

async function call<T>(method: 'GET' | 'POST' | 'DELETE', path: string, body?: unknown): Promise<T> {
  const res = await fetchWithAuth(`${getApiBaseUrl()}${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const d = data?.detail;
    throw new SwapApiError(typeof d === 'string' ? d : d?.message || 'Could not load alternatives. Please try again.',
      res.status, typeof d === 'object' ? d?.error_code : undefined);
  }
  return data as T;
}

const base = (tripId: string) => `/api/itinerary/${encodeURIComponent(tripId)}`;
export const fetchAlternatives = (tripId: string, slotId: string) =>
  call<SwapAlternatives>('GET', `${base(tripId)}/slots/${encodeURIComponent(slotId)}/alternatives`);
export const postSwap = (tripId: string, slotId: string, optionId: string) =>
  call<SwapResult>('POST', `${base(tripId)}/slots/${encodeURIComponent(slotId)}/swap`, { activity_id: optionId });
export const deleteSlot = (tripId: string, slotId: string) =>
  call<SwapResult>('DELETE', `${base(tripId)}/slots/${encodeURIComponent(slotId)}`);
export const postUndo = (tripId: string) => call<SwapResult>('POST', `${base(tripId)}/undo`);

// ------------------------------------------------------------------ store
export interface OpenSlot { tripId: string; slotId: string; title: string; dayNumber?: number; destination?: string }
export interface SwapState {
  open: OpenSlot | null;
  /** the stay estimate the server used, kept for the live bar when trip.budget.reserve is missing */
  stay: Record<string, number>;
  change: { tripId: string; text: string; warnings: SwapWarning[]; canUndo: boolean } | null;
  /** trips whose plan now holds a swapped-in place with an ESTIMATED cost (the bar says "est.") */
  estimated: Record<string, boolean>;
}

let state: SwapState = { open: null, stay: {}, change: null, estimated: {} };
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((l) => l());
export const getSwapState = (): SwapState => state;
export const setSwapState = (patch: Partial<SwapState>): void => { state = { ...state, ...patch }; emit(); };
export const useSwapState = (): SwapState =>
  useSyncExternalStore((cb) => { listeners.add(cb); return () => listeners.delete(cb); }, getSwapState, getSwapState);

export const openAlternatives = (slot: OpenSlot): void => setSwapState({ open: slot });
export const closeAlternatives = (): void => setSwapState({ open: null });
export const rememberStay = (tripId: string, stay: number): void => setSwapState({ stay: { ...state.stay, [tripId]: stay } });
