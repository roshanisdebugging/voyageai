/**
 * Alternatives / swap (pure; unit-tested in tests/swapAlternatives.test.mjs). The server (swap_engine.py) chooses,
 * filters and orders the options; this file only formats what it returns and keeps the live budget bar's numbers.
 */

export type SwapBucket = 'UPGRADE' | 'SIMILAR' | 'SAVER';

export interface SwapOption {
  id: string;
  placeId: string;
  name: string;
  image: string | null;
  bucket: SwapBucket;
  cost: number;
  costEstimated: boolean;
  cost_delta: number;
  score: number;
  score_delta: number | null;
  rating: number | null;
  distance_m: number | null;
  badges: string[];
  checkMenu: boolean;
  why: string;
}

export interface SwapTotals {
  budget: number | null;
  committed: number;
  left: number | null;
  activities: number;
  fixed: { stay: number; transport: number };
}

export interface SwapAlternatives {
  current: { id: string; name: string; timeSlot: string; cost: number | null; kind: string | null; pinned: boolean };
  options: SwapOption[];
  headroom_inr: number | null;
  headroom_limited: boolean;
  upgrade_gap_inr: number | null;
  totals: SwapTotals;
}

export interface SwapWarning { slot_id: string; title: string; code: string; message: string }

export interface SwapResult {
  plan_diff: {
    changed: { slotId: string; before: { name: string; cost: number | null }; after: { name: string; cost: number; costEstimated?: boolean } }[];
    moved: { slotId: string; title: string; from: string; to: string }[];
    /** a removal: the stop that was deleted (its cost goes back to the budget) */
    removed?: { slotId: string; name: string; cost: number | null }[];
    dayEmpty?: boolean;
    restored?: string | null;
  };
  totals: SwapTotals;
  warnings: SwapWarning[];
  can_undo: boolean;
  label?: string;
}

export const inr = (n: number): string => `₹${Math.round(n).toLocaleString('en-IN')}`;

const finite = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null);

export interface BudgetBar {
  hasBudget: boolean;
  budget: number;
  committed: number;
  left: number;
  over: boolean;
  /** committed as 0..100 of the budget */
  pct: number;
  label: string;
}

/** Spent / total / left as the swap engine counts them: committed = stay + travel there and back + the known activity
 * costs (so a swap moves the bar by exactly cost(new) - cost(old)). */
export function budgetBar(budget: unknown, activities: number, transport: number, stay: number): BudgetBar {
  const total = finite(budget);
  const committed = Math.max(0, activities) + Math.max(0, transport) + Math.max(0, stay);
  if (total === null || total <= 0) {
    return { hasBudget: false, budget: 0, committed, left: 0, over: false, pct: 0, label: `Committed ${inr(committed)} · no budget set` };
  }
  const left = total - committed;
  const over = left < 0;
  return {
    hasBudget: true, budget: total, committed, left, over,
    pct: Math.min(100, Math.max(0, Math.round((committed / total) * 100))),
    label: over ? `Committed ${inr(committed)} of ${inr(total)} · ${inr(-left)} over`
      : `Committed ${inr(committed)} of ${inr(total)} · ${inr(left)} left`,
  };
}

/** "+₹900" / "−₹440" / "same cost". */
export function deltaText(delta: number): string {
  if (!delta) return 'same cost';
  return `${delta > 0 ? '+' : '−'}${inr(Math.abs(delta))}`;
}

export const BUCKET_LABEL: Record<SwapBucket, string> = { UPGRADE: 'Upgrade', SIMILAR: 'Similar', SAVER: 'Saver' };

/** The line under the list when the room left can't fit a dearer option. */
export function headroomNote(a: Pick<SwapAlternatives, 'headroom_inr' | 'headroom_limited' | 'upgrade_gap_inr'>): string | null {
  if (!a.headroom_limited || a.headroom_inr === null) return null;
  const left = Math.max(0, a.headroom_inr);
  const gap = a.upgrade_gap_inr;
  return `${inr(left)} left — pricier options need ${gap ? `${inr(gap)} more` : 'more'} room`;
}

/** The "what changed" strip after a swap. */
export function changeSummary(r: SwapResult): string {
  if (r.plan_diff.restored) {
    const label = r.plan_diff.restored;
    return label.startsWith('Removed ') ? `Brought back ${label.slice('Removed '.length)}` : `Restored: ${label}`;
  }
  const gone = r.plan_diff.removed?.[0];
  if (gone) {
    const freed = gone.cost && gone.cost > 0 ? ` · ${inr(gone.cost)} back in your budget` : '';
    const moved = r.plan_diff.moved.length ? ` · ${r.plan_diff.moved.length} later stop${r.plan_diff.moved.length > 1 ? 's' : ''} moved` : '';
    return `Removed ${gone.name}${freed}${r.plan_diff.dayEmpty ? ' · this day is now free' : ''}${moved}`;
  }
  const c = r.plan_diff.changed[0];
  if (!c) return 'Plan updated';
  const diff = c.before.cost === null ? '' : ` (${deltaText(c.after.cost - c.before.cost)})`;
  const moved = r.plan_diff.moved.length ? ` · ${r.plan_diff.moved.length} later stop${r.plan_diff.moved.length > 1 ? 's' : ''} moved` : '';
  return `${c.before.name} → ${c.after.name}${diff}${moved}`;
}
