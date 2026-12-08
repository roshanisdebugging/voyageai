/**
 * Budget AI: type a new budget, see what the AI would change in the generated trip, tick what you want, apply, undo.
 * The server (backend/budget_rebalance.py) picks and checks the changes; this only shows them and adds up the ticks
 * (budgetRebalance.ts). Nothing is saved until "Apply".
 */
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { AlertTriangle, ArrowRight, Check, Trash2, Undo2, Wallet } from 'lucide-react';
import { useTrip } from '../../features/trip/TripContext';
import { WsError } from '../../services/wsClient';
import type { BudgetRebalanceChange, BudgetRebalanceProposal } from '../../features/trip/types';
import { ItineraryAiDialog } from './ItineraryAiDialog';
import { inr, parseBudgetInput, plannedCost } from './budgetStrip';
import { defaultSelection, groupByDay, presetAmounts, selectionTotals } from './budgetRebalance';

type Stage = 'edit' | 'loading' | 'preview' | 'applying' | 'done' | 'undone';

interface Props {
  tripId: string;
  /** Run the preview straight away for this amount (the strip's "Fit plan to budget"). */
  initialAmount?: number | null;
  onDismiss: () => void;
}

const dayLabel = (dayNumber: number, date: string) => {
  const d = date ? new Date(`${date}T00:00:00`) : null;
  const when = d && !Number.isNaN(d.getTime()) ? ` · ${d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}` : '';
  return `Day ${dayNumber}${when}`;
};

const signed = (n: number) => `${n < 0 ? '−' : '+'}${inr(Math.abs(n))}`;

const buttonPrimary = 'min-h-11 flex-1 rounded-2xl bg-(--color-primary) px-3 py-3 text-xs font-extrabold text-white shadow-xs press-scale hover:brightness-[0.93] disabled:opacity-60 dark:text-[#092319]';
const buttonQuiet = 'min-h-11 rounded-2xl border border-(--itinerary-control-border) bg-(--color-surface-elevated) px-4 py-3 text-xs font-extrabold text-(--color-text-primary) press-scale disabled:opacity-60';

export const BudgetRebalanceDialog: React.FC<Props> = ({ tripId, initialAmount = null, onDismiss }) => {
  const { currentTrip, currentItinerary, proposeBudgetRebalance, applyBudgetRebalance, undoBudgetRebalance, lastBudgetUndo } = useTrip();
  const currentBudget = currentTrip?.budget?.targetAmount ?? null;
  const planned = plannedCost(currentItinerary);

  const [stage, setStage] = useState<Stage>('edit');
  const [value, setValue] = useState(() => String(Math.round(initialAmount ?? currentBudget ?? 0) || ''));
  const [proposal, setProposal] = useState<BudgetRebalanceProposal | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [error, setError] = useState<{ message: string; stale: boolean } | null>(null);
  const [result, setResult] = useState<{ undoId: string | null; applied: number; plannedAfter: number; amount: number } | null>(null);
  const [earlierUndo, setEarlierUndo] = useState<{ undoId: string; changes: number } | null>(null);
  const started = useRef(false);

  const fail = (err: unknown, fallback: string) => {
    const status = err instanceof WsError ? err.status : undefined;
    setError({ message: (err as Error)?.message || fallback, stale: status === 409 || status === 410 });
  };

  const runPreview = async (raw: string) => {
    const parsed = parseBudgetInput(raw);
    if (parsed.amount === null) { setError({ message: parsed.error || 'Enter the budget in rupees.', stale: false }); return; }
    setError(null);
    setStage('loading');
    try {
      const p = await proposeBudgetRebalance(tripId, parsed.amount);
      setProposal(p);
      setSelected(defaultSelection(p));
      setStage('preview');
    } catch (err) {
      fail(err, "Couldn't work out changes right now. Please try again.");
      setStage('edit');
    }
  };

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    if (initialAmount) void runPreview(String(initialAmount));
    else void lastBudgetUndo(tripId).then((u) => { if (u) setEarlierUndo({ undoId: u.undoId, changes: u.changes }); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const totals = useMemo(() => (proposal ? selectionTotals(proposal, selected) : null), [proposal, selected]);
  const groups = useMemo(() => groupByDay(proposal?.changes || []), [proposal]);
  const canApplyChanges = Boolean(proposal?.proposalId);

  const toggle = (id: string) => setSelected((prev) => {
    const next = new Set(prev);
    if (!next.delete(id)) next.add(id);
    return next;
  });

  const apply = async () => {
    if (!proposal) return;
    const ids = canApplyChanges ? [...selected] : [];
    setError(null);
    setStage('applying');
    try {
      const res = await applyBudgetRebalance(tripId, ids.length ? proposal.proposalId : null, ids, proposal.newBudget);
      setResult({ ...res, amount: proposal.newBudget, plannedAfter: res.plannedAfter || totals?.plannedAfter || 0 });
      setStage('done');
    } catch (err) {
      fail(err, "Couldn't save these changes. Nothing was changed.");
      setStage('preview');
    }
  };

  const undo = async (undoId: string) => {
    setError(null);
    setStage('applying');
    try {
      await undoBudgetRebalance(tripId, undoId);
      setEarlierUndo(null);
      setStage('undone');
    } catch (err) {
      fail(err, "Couldn't undo. Nothing was changed.");
      setStage(result ? 'done' : 'edit');
    }
  };

  const busy = stage === 'loading' || stage === 'applying';
  const presets = presetAmounts(currentBudget || planned || 0);

  const headline = (() => {
    if (!proposal) return '';
    if (proposal.direction === 'CUT') return `Your plan is ${inr(proposal.plannedBefore - proposal.newBudget)} over ${inr(proposal.newBudget)}.`;
    if (proposal.direction === 'UPGRADE') return `You have ${inr(proposal.newBudget - proposal.plannedBefore)} to spare on ${inr(proposal.newBudget)}.`;
    return `Your plan fits ${inr(proposal.newBudget)}.`;
  })();

  const description = stage === 'edit' || stage === 'loading'
    ? 'Enter a new budget and the AI adjusts your trip to fit it'
    : stage === 'done' || stage === 'undone' ? 'Your itinerary has been updated' : 'Pick the changes you want, nothing is saved until you apply';

  const footer = (() => {
    if (stage === 'done' || stage === 'undone') {
      return (
        <div className="flex gap-2">
          {stage === 'done' && result?.undoId && (
            <button type="button" className={buttonQuiet} onClick={() => void undo(result.undoId!)}>
              <span className="flex items-center gap-1.5"><Undo2 className="size-3.5" aria-hidden="true" />Undo</span>
            </button>
          )}
          <button type="button" className={buttonPrimary} onClick={onDismiss}>Done</button>
        </div>
      );
    }
    if (stage === 'preview' || stage === 'applying') {
      const n = canApplyChanges ? selected.size : 0;
      const label = stage === 'applying' ? 'Saving…' : n > 0 ? `Apply ${n} change${n === 1 ? '' : 's'}` : 'Save budget only';
      return (
        <div className="flex gap-2">
          <button type="button" className={buttonQuiet} disabled={busy} onClick={() => { setError(null); setStage('edit'); }}>Back</button>
          <button type="button" className={buttonPrimary} disabled={busy} onClick={() => void apply()}>{label}</button>
        </div>
      );
    }
    return (
      <button type="button" className={`${buttonPrimary} w-full`} disabled={busy} onClick={() => void runPreview(value)}>
        {stage === 'loading' ? 'Finding changes…' : 'Preview changes'}
      </button>
    );
  })();

  return (
    <ItineraryAiDialog icon={Wallet} title="Budget AI" description={description} footer={footer} onDismiss={onDismiss}>
      <div aria-live="polite" className="space-y-3.5">
        {(stage === 'edit' || stage === 'loading') && (
          <>
            <dl className="grid grid-cols-2 gap-2 text-center">
              <div className="rounded-2xl border border-(--itinerary-border) bg-(--color-surface-elevated) p-2.5">
                <dt className="text-[10px] font-bold uppercase text-(--color-text-secondary)">Budget</dt>
                <dd className="text-sm font-black tabular-nums">{currentBudget ? inr(currentBudget) : 'Not set'}</dd>
              </div>
              <div className="rounded-2xl border border-(--itinerary-border) bg-(--color-surface-elevated) p-2.5">
                <dt className="text-[10px] font-bold uppercase text-(--color-text-secondary)">Planned</dt>
                <dd className="text-sm font-black tabular-nums">{planned !== null ? inr(planned) : 'Unknown'}</dd>
              </div>
            </dl>
            <div className="space-y-2">
              <label htmlFor="budget-ai-amount" className="text-xs font-extrabold text-(--color-text-primary)">New budget (₹)</label>
              <input
                id="budget-ai-amount" type="text" inputMode="numeric" autoFocus value={value} disabled={busy}
                onChange={(e) => setValue(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); void runPreview(value); } }}
                placeholder="e.g. 25000"
                className="min-h-11 w-full rounded-xl border border-(--color-border) bg-(--color-surface-elevated) px-3 text-sm font-semibold tabular-nums text-(--color-text-primary) dark:border-zinc-700"
              />
              {presets.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {presets.map((p) => (
                    <button key={p} type="button" disabled={busy} onClick={() => setValue(String(p))}
                      className="min-h-9 rounded-full border border-(--itinerary-control-border) px-3 text-[11px] font-bold tabular-nums text-(--color-primary) press-scale">
                      {inr(p)}
                    </button>
                  ))}
                </div>
              )}
              <p className="text-[11px] font-medium text-(--itinerary-muted)">
                Lower it and the AI finds cheaper swaps. Raise it and it upgrades stops to use the extra. Activities you've done, confirmed or booked stay as they are.
              </p>
            </div>
            {earlierUndo && stage === 'edit' && (
              <div className="flex items-center justify-between gap-2 rounded-2xl border border-(--itinerary-border) bg-(--itinerary-accent-surface) p-3">
                <p className="text-xs font-semibold">Last Budget AI update changed {earlierUndo.changes} stop{earlierUndo.changes === 1 ? '' : 's'}.</p>
                <button type="button" className={buttonQuiet} onClick={() => void undo(earlierUndo.undoId)}>Undo</button>
              </div>
            )}
          </>
        )}

        {(stage === 'preview' || stage === 'applying') && proposal && totals && (
          <>
            <div className="rounded-2xl border border-(--itinerary-border) bg-(--color-surface-elevated) p-3">
              <p className="text-xs font-extrabold">{headline}</p>
              <p className="mt-1 text-sm font-black tabular-nums">
                {inr(proposal.plannedBefore)} <ArrowRight className="mx-1 inline size-3.5" aria-hidden="true" />
                <span className={totals.withinBudget ? 'text-(--color-primary)' : 'text-rose-700 dark:text-rose-400'}>{inr(totals.plannedAfter)}</span>
                <span className="ml-2 text-[11px] font-bold text-(--color-text-secondary)">of {inr(proposal.newBudget)}</span>
              </p>
              {!totals.withinBudget && selected.size > 0 && (
                <p className="mt-1 text-[11px] font-semibold text-rose-700 dark:text-rose-400">Still {inr(totals.overBy)} over with these picks.</p>
              )}
            </div>

            {proposal.notes.map((note) => (
              <p key={note} className="flex items-start gap-2 rounded-2xl bg-(--color-surface-elevated) p-3 text-xs font-medium text-(--color-text-secondary)">
                <AlertTriangle className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />{note}
              </p>
            ))}
            {proposal.changes.length > 0 && !canApplyChanges && (
              <p className="text-xs font-semibold text-rose-700 dark:text-rose-400" role="alert">
                These changes can't be applied right now. You can still save the new budget.
              </p>
            )}

            {groups.map((g) => (
              <section key={g.dayNumber} aria-label={dayLabel(g.dayNumber, g.date)} className="space-y-2">
                <h4 className="text-[11px] font-extrabold uppercase tracking-wider text-(--itinerary-accent)">{dayLabel(g.dayNumber, g.date)}</h4>
                {g.changes.map((c) => (
                  <ChangeRow key={c.id} change={c} checked={selected.has(c.id)} disabled={!canApplyChanges || busy} onToggle={() => toggle(c.id)} />
                ))}
              </section>
            ))}
          </>
        )}

        {stage === 'done' && result && (
          <div className="flex items-start gap-2.5 rounded-2xl border border-(--itinerary-border) bg-(--itinerary-accent-surface) p-3">
            <Check className="mt-0.5 size-4 shrink-0 text-(--color-primary)" aria-hidden="true" />
            <div>
              <p className="text-sm font-extrabold">Budget set to {inr(result.amount)}</p>
              <p className="text-xs font-medium text-(--color-text-secondary)">
                {result.applied > 0
                  ? `${result.applied} change${result.applied === 1 ? '' : 's'} applied. Your plan now costs ${inr(result.plannedAfter)}.`
                  : 'No stops were changed.'}
              </p>
            </div>
          </div>
        )}
        {stage === 'undone' && (
          <p className="rounded-2xl bg-(--color-surface-elevated) p-3 text-sm font-bold">Your earlier plan and budget are back.</p>
        )}

        {error && (
          <div role="alert" className="space-y-2 rounded-2xl border border-rose-300 bg-rose-50 p-3 dark:border-rose-900 dark:bg-rose-950/40">
            <p className="text-xs font-semibold text-rose-700 dark:text-rose-300">{error.message}</p>
            {error.stale && (
              <button type="button" className={buttonQuiet} onClick={() => void runPreview(String(proposal?.newBudget ?? value))}>
                Refresh suggestions
              </button>
            )}
          </div>
        )}
      </div>
    </ItineraryAiDialog>
  );
};

const ChangeRow: React.FC<{ change: BudgetRebalanceChange; checked: boolean; disabled: boolean; onToggle: () => void }> = ({ change: c, checked, disabled, onToggle }) => (
  <label className={`flex cursor-pointer items-start gap-2.5 rounded-2xl border p-3 ${checked ? 'border-(--color-primary)/50 bg-(--color-surface-elevated)' : 'border-(--itinerary-border)'}`}>
    <input type="checkbox" checked={checked} disabled={disabled} onChange={onToggle} className="mt-0.5 size-4 shrink-0 accent-(--color-primary)" />
    <div className="min-w-0 flex-1 space-y-1">
      <p className="text-xs font-medium text-(--color-text-secondary)">
        {c.timeSlot && <span className="font-bold">{c.timeSlot} · </span>}
        <span className={c.kind === 'REMOVE' ? 'font-bold text-(--color-text-primary)' : 'line-through'}>{c.before.title}</span>
        <span className="tabular-nums"> ({inr(c.before.cost)})</span>
      </p>
      {c.after ? (
        <p className="text-xs font-extrabold text-(--color-text-primary)">
          <ArrowRight className="mr-1 inline size-3" aria-hidden="true" />{c.after.title}
          <span className="font-semibold tabular-nums"> ({inr(c.after.cost)})</span>
          {c.after.verifyStatus !== 'verified' && (
            <span className="ml-1.5 rounded-md bg-(--color-surface-elevated) px-1.5 py-0.5 text-[10px] font-bold text-(--itinerary-muted)">not checked on Google</span>
          )}
        </p>
      ) : (
        <p className="flex items-center gap-1 text-xs font-extrabold text-rose-700 dark:text-rose-400"><Trash2 className="size-3" aria-hidden="true" />Remove from the plan</p>
      )}
      {c.reason && <p className="text-[11px] font-medium text-(--itinerary-muted)">{c.reason}</p>}
    </div>
    <span className={`shrink-0 text-xs font-black tabular-nums ${c.delta < 0 ? 'text-(--color-primary)' : 'text-(--itinerary-accent)'}`}>{signed(c.delta)}</span>
  </label>
);
