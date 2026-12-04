/** The shape of an itinerary while it is being fetched (desktop). */
export const ItinerarySkeleton = () => (
  <div role="status" aria-label="Loading itinerary" className="space-y-4">
    <div className="flex gap-2">
      {[0, 1, 2, 3, 4].map(i => <div key={i} className="h-10 w-16 rounded-2xl bg-[var(--color-surface-elevated)] animate-pulse motion-reduce:animate-none" />)}
    </div>
    {[0, 1, 2].map(i => (
      <div key={i} className="space-y-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] p-4 dark:border-zinc-700">
        <div className="h-3 w-28 rounded bg-[var(--color-surface-elevated)] animate-pulse motion-reduce:animate-none" />
        <div className="h-5 w-2/3 rounded bg-[var(--color-surface-elevated)] animate-pulse motion-reduce:animate-none" />
        <div className="h-3 w-1/2 rounded bg-[var(--color-surface-elevated)] animate-pulse motion-reduce:animate-none" />
        <div className="h-10 w-full rounded-xl bg-[var(--color-surface-elevated)] animate-pulse motion-reduce:animate-none" />
      </div>
    ))}
  </div>
);
