import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface Props {
  onRetry: () => void;
  retrying?: boolean;
  className?: string;
}

/** The trip list could not be loaded. The d-* classes style it from 1024px, the max-lg ones below. */
export const TripsLoadError: React.FC<Props> = ({ onRetry, retrying, className = '' }) => (
  <div role="alert" className={`d-card flex flex-col items-center gap-3 px-8 py-16 text-center max-lg:rounded-3xl max-lg:border max-lg:border-(--color-border) max-lg:bg-(--color-surface) max-lg:px-6 max-lg:py-8 max-lg:shadow-xs ${className}`}>
    <span className="d-trip-state-icon max-lg:flex max-lg:size-12 max-lg:items-center max-lg:justify-center max-lg:rounded-2xl max-lg:bg-rose-100 max-lg:text-rose-800 dark:max-lg:bg-rose-950 dark:max-lg:text-rose-200" data-danger>
      <AlertTriangle className="size-6" aria-hidden="true" />
    </span>
    <h2 className="text-lg font-extrabold text-[var(--color-text-primary)] max-lg:text-base">Couldn't load your trips</h2>
    <p className="text-sm text-[var(--color-text-secondary)] max-lg:text-xs">Check your connection and try again.</p>
    <button type="button" onClick={onRetry} disabled={retrying} className="d-btn d-btn-soft mt-3 !min-h-12 !px-8 max-lg:inline-flex max-lg:items-center max-lg:justify-center max-lg:gap-2 max-lg:rounded-2xl max-lg:bg-(--color-primary) max-lg:text-xs max-lg:font-extrabold max-lg:text-white max-lg:disabled:opacity-60 dark:max-lg:text-zinc-950">
      <RefreshCw className={`size-4 ${retrying ? 'motion-safe:animate-spin' : ''}`} aria-hidden="true" /> {retrying ? 'Retrying…' : 'Retry'}
    </button>
  </div>
);
