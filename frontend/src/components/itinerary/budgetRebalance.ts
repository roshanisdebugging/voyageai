/**
 * Budget AI dialog logic (pure; unit-tested in tests/budgetRebalance.test.mjs).
 * The server decides the changes and their rupee deltas; here we only add up what the user ticked.
 */
import type { BudgetRebalanceChange, BudgetRebalanceProposal } from '../../features/trip/types';
import { MAX_BUDGET_INR, MIN_BUDGET_INR } from './budgetStrip';

/** The changes the AI recommends (ticked when the preview opens). */
export function defaultSelection(p: Pick<BudgetRebalanceProposal, 'changes'>): Set<string> {
  return new Set((p.changes || []).filter((c) => c.recommended).map((c) => c.id));
}

export interface SelectionTotals {
  plannedAfter: number;
  /** rupees added (+) or saved (-) by the ticked changes */
  delta: number;
  withinBudget: boolean;
  overBy: number;
}

export function selectionTotals(
  p: Pick<BudgetRebalanceProposal, 'changes' | 'plannedBefore' | 'newBudget'>,
  selected: ReadonlySet<string>,
): SelectionTotals {
  const delta = (p.changes || []).reduce((sum, c) => (selected.has(c.id) ? sum + (c.delta || 0) : sum), 0);
  const plannedAfter = Math.max(0, p.plannedBefore + delta);
  return { plannedAfter, delta, withinBudget: plannedAfter <= p.newBudget, overBy: Math.max(0, plannedAfter - p.newBudget) };
}

export interface DayGroup {
  dayNumber: number;
  date: string;
  changes: BudgetRebalanceChange[];
}

/** Changes grouped by day, days in order; within a day the order the server sent (time of day) is kept. */
export function groupByDay(changes: BudgetRebalanceChange[]): DayGroup[] {
  const byDay = new Map<number, DayGroup>();
  for (const c of changes || []) {
    let g = byDay.get(c.dayNumber);
    if (!g) { g = { dayNumber: c.dayNumber, date: c.date, changes: [] }; byDay.set(c.dayNumber, g); }
    g.changes.push(c);
  }
  return [...byDay.values()].sort((a, b) => a.dayNumber - b.dayNumber);
}

const roundTo500 = (n: number) => Math.round(n / 500) * 500;

/** Quick amounts under the field: -20%, -10%, +10%, +25% of `current`, to the nearest ₹500, inside the allowed range. */
export function presetAmounts(current: number): number[] {
  if (!Number.isFinite(current) || current <= 0) return [];
  const out: number[] = [];
  for (const f of [0.8, 0.9, 1.1, 1.25]) {
    const v = Math.min(MAX_BUDGET_INR, Math.max(MIN_BUDGET_INR, roundTo500(current * f)));
    if (v !== Math.round(current) && !out.includes(v)) out.push(v);
  }
  return out;
}
