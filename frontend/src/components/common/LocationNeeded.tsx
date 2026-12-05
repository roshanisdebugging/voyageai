import React from 'react';
import { MapPinOff, Navigation } from 'lucide-react';

/** Shown where something needs the device's position and there is none. The button asks the browser again. */
export const LocationNeeded: React.FC<{ onLocate: () => void }> = ({ onLocate }) => (
  <div role="status" className="mt-6 flex flex-col items-center gap-2 rounded-3xl border border-(--color-border) bg-(--color-surface) px-6 py-12 text-center">
    <span className="mb-2 grid size-12 place-items-center rounded-2xl bg-(--color-surface-elevated) text-(--color-primary)">
      <MapPinOff className="size-6" aria-hidden="true" />
    </span>
    <h2 className="text-lg font-extrabold text-(--color-text-primary)">Turn on location</h2>
    <p className="max-w-xs text-sm text-(--color-text-secondary)">We don't know where you are, so there is nothing nearby to show yet.</p>
    <button
      type="button"
      onClick={onLocate}
      className="mt-3 inline-flex min-h-12 items-center gap-2 rounded-xl bg-(--color-primary) px-6 text-sm font-bold text-white hover:brightness-95 dark:text-zinc-950"
    >
      <Navigation className="size-4" aria-hidden="true" /> Turn on location
    </button>
  </div>
);
