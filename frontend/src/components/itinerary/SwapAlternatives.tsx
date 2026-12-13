/**
 * Alternatives for one slot: a sheet with up to 4 options (the server chooses, filters and orders them), a live budget
 * bar (committed / total / left) and a "what changed" strip with Undo. Mounted once, in the itinerary's shared overlays,
 * so the phone layout and the desktop layout both get it without being restructured.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { AlertCircle, ArrowRight, RefreshCw, Sparkles, Undo2, X } from 'lucide-react';
import { Portal } from '../common/Portal';
import { SafeImage } from '../common/SafeImage';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';
import { useDialogKeys } from '../../hooks/useDialogKeys';
import {
  SwapApiError, closeAlternatives, fetchAlternatives, getSwapState, postSwap, postUndo, rememberStay, setSwapState,
  useSwapState,
} from '../../features/itinerary/swapAlternatives';
import {
  BUCKET_LABEL, budgetBar, changeSummary, deltaText, headroomNote, inr, type SwapAlternatives as Alternatives,
  type SwapOption,
} from '../../features/itinerary/swapLogic';
import { plannedCost, transportBudgetCost, tripPlaces } from './budgetStrip';
import './itineraryDialog.css';

const BUCKET_TONE: Record<SwapOption['bucket'], string> = {
  UPGRADE: 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950 dark:text-amber-200 dark:border-amber-800',
  SIMILAR: 'bg-[#E8F0EE] text-[var(--color-primary)] border-[#355F58]/30 dark:bg-[#12332B] dark:border-emerald-800',
  SAVER: 'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950 dark:text-emerald-200 dark:border-emerald-800',
};

export const SwapAlternativesHost: React.FC = () => (
  <>
    <AlternativesSheet />
    <LiveBudgetBar />
  </>
);

// ------------------------------------------------------------------ the sheet

const AlternativesSheet: React.FC = () => {
  const { open } = useSwapState();
  const { refetchItinerary } = useTrip();
  const { openSwapAssistant } = useApp();
  const [data, setData] = useState<Alternatives | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const dialogRef = useRef<HTMLDivElement>(null);
  useDialogKeys(!!open, closeAlternatives, dialogRef);

  useEffect(() => {
    if (!open) { setData(null); setError(null); return; }
    let live = true;
    setLoading(true); setError(null); setData(null);
    fetchAlternatives(open.tripId, open.slotId)
      .then((d) => { if (live) { setData(d); rememberStay(open.tripId, d.totals.fixed.stay); } })
      .catch((e) => { if (live) setError(e instanceof SwapApiError ? e.message : 'Could not load alternatives. Please try again.'); })
      .finally(() => { if (live) setLoading(false); });
    return () => { live = false; };
  }, [open]);

  const choose = useCallback(async (opt: SwapOption) => {
    if (!open) return;
    setBusyId(opt.id); setError(null);
    try {
      const r = await postSwap(open.tripId, open.slotId, opt.id);
      setSwapState({ change: { tripId: open.tripId, text: changeSummary(r), warnings: r.warnings, canUndo: r.can_undo },
        estimated: { ...getSwapState().estimated, [open.tripId]: getSwapState().estimated[open.tripId] || r.plan_diff.changed.some((c) => c.after.costEstimated) } });
      await refetchItinerary(open.tripId);
      closeAlternatives();
    } catch (e) {
      setError(e instanceof SwapApiError ? e.message : 'Could not swap. Please try again.');
    } finally {
      setBusyId(null);
    }
  }, [open, refetchItinerary]);

  if (!open) return null;
  const note = data ? headroomNote(data) : null;
  return (
    <Portal>
      <div ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby="alt-title"
        className="itinerary-dialog fixed inset-0 z-[var(--z-modal)] flex items-center-safe justify-center p-4 animate-fadeIn overflow-y-auto">
        <div className="itinerary-dialog__panel relative w-full max-w-lg rounded-[20px] p-5 space-y-4 flex flex-col">
          <div className="itinerary-dialog__divider flex shrink-0 items-center justify-between gap-3 border-b pb-3">
            <div className="min-w-0 space-y-0.5">
              <span className="itinerary-dialog__label px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase flex items-center gap-1 w-fit">
                <Sparkles className="itinerary-dialog__accent w-3 h-3" /> Alternatives
              </span>
              <h2 id="alt-title" className="text-base font-black tracking-tight wrap-anywhere">Swap “{open.title}”</h2>
              {data && (
                <p className="itinerary-dialog__muted text-xs font-semibold">
                  {data.current.timeSlot} · now {data.current.cost == null ? 'cost not listed' : inr(data.current.cost)}
                  {data.headroom_inr !== null && ` · ${data.headroom_inr >= 0 ? `${inr(data.headroom_inr)} left in budget` : `${inr(-data.headroom_inr)} over budget`}`}
                </p>
              )}
            </div>
            <button type="button" onClick={closeAlternatives} aria-label="Close alternatives"
              className="itinerary-dialog__button grid place-items-center min-w-11 shrink-0 rounded-full transition-colors press-scale">
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="itinerary-dialog__scroll flex-1 min-h-0 overflow-y-auto space-y-3 pr-1">
            {loading && (
              <div role="status" className="py-12 text-center space-y-3">
                <RefreshCw className="itinerary-dialog__accent w-7 h-7 animate-spin mx-auto" />
                <p className="itinerary-dialog__muted text-xs font-bold">Finding places that fit this slot…</p>
              </div>
            )}
            {error && (
              <div role="alert" className="itinerary-dialog__error p-4 rounded-2xl border text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" /><span>{error}</span>
              </div>
            )}
            {data && data.options.length === 0 && !error && (
              <div role="status" className="itinerary-dialog__muted py-8 text-center text-xs">
                Nothing else fits this slot right now (open then, within budget, reachable in time).
              </div>
            )}
            {data?.options.map((o) => (
              <div key={o.id} className="itinerary-dialog__card p-3 rounded-2xl border flex gap-3">
                <div className="w-16 h-16 shrink-0 overflow-hidden rounded-xl">
                  <SafeImage src={o.image} alt={o.name} category={data.current.kind === 'food' ? 'Food' : 'Sights'} placeholderName={o.name} />
                </div>
                <div className="min-w-0 flex-1 space-y-1.5">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="text-sm font-extrabold leading-snug wrap-anywhere">{o.name}</h3>
                    <span className={`shrink-0 text-[10px] font-black px-2 py-0.5 rounded-full border ${BUCKET_TONE[o.bucket]}`}>
                      {BUCKET_LABEL[o.bucket]}
                    </span>
                  </div>
                  <p className="text-xs font-bold">
                    {o.rating != null && <span>★ {o.rating.toFixed(1)} · </span>}
                    <span>{inr(o.cost)}{o.costEstimated && <span className="itinerary-dialog__muted text-[10px] font-semibold"> est.</span>}</span>
                    <span className="itinerary-dialog__muted"> ({deltaText(o.cost_delta)})</span>
                  </p>
                  <p className="itinerary-dialog__muted text-xs font-medium">{o.why}</p>
                  {o.badges.length > 0 && (
                    <div className="flex flex-wrap gap-1">
                      {o.badges.map((b) => (
                        <span key={b} className={`text-[10px] font-bold px-1.5 py-0.5 rounded-md border ${b === 'checkMenu' ? 'bg-amber-50 text-amber-800 border-amber-200' : 'itinerary-dialog__label'}`}>
                          {b === 'checkMenu' ? 'Check menu for your diet' : b}
                        </span>
                      ))}
                    </div>
                  )}
                  <button type="button" disabled={busyId !== null} onClick={() => choose(o)}
                    className="mt-1 py-2 px-3 rounded-xl bg-[var(--color-primary)] text-white text-xs font-bold flex items-center gap-1.5 press-scale disabled:opacity-50 min-h-[40px]">
                    {busyId === o.id ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <ArrowRight className="w-3.5 h-3.5" />}
                    <span>{busyId === o.id ? 'Swapping…' : 'Swap this in'}</span>
                  </button>
                </div>
              </div>
            ))}
            {note && <p role="status" className="itinerary-dialog__muted text-xs font-bold text-center">{note}</p>}
            {data?.options.some((o) => o.costEstimated) && (
              <p className="itinerary-dialog__muted text-[11px] text-center">est. = an estimate for your group; check the price on the spot.</p>
            )}
          </div>

          <button type="button"
            onClick={() => { closeAlternatives(); openSwapAssistant({ tripId: open.tripId, activityId: open.slotId, activityName: open.title, selectedDay: open.dayNumber ?? 1, destination: open.destination || '' }); }}
            className="itinerary-dialog__button shrink-0 py-2.5 rounded-xl text-xs font-bold press-scale">
            Ask AI for other ideas instead
          </button>
        </div>
      </div>
    </Portal>
  );
};

// ------------------------------------------------------------------ live budget bar + "what changed" strip

const LiveBudgetBar: React.FC = () => {
  const { currentTrip, currentItinerary, transports, refetchItinerary } = useTrip();
  const { change, stay, estimated } = useSwapState();
  const [undoing, setUndoing] = useState(false);
  if (!currentTrip || !currentItinerary?.days?.length) return null;

  const activities = plannedCost(currentItinerary) ?? 0;
  const travel = transportBudgetCost(transports, tripPlaces(currentTrip));
  const stays = currentTrip.budget?.reserve?.stays ?? stay[currentTrip.id] ?? 0;
  const bar = budgetBar(currentTrip.budget?.targetAmount, activities, travel, stays);
  if (!bar.hasBudget && !change) return null;
  const mine = change && change.tripId === currentTrip.id ? change : null;

  const undo = async () => {
    setUndoing(true);
    try {
      const r = await postUndo(currentTrip.id);
      await refetchItinerary(currentTrip.id);
      setSwapState({ change: { tripId: currentTrip.id, text: changeSummary(r), warnings: [], canUndo: r.can_undo },
        estimated: r.can_undo ? estimated : { ...estimated, [currentTrip.id]: false } });
    } catch (e) {
      setSwapState({ change: { tripId: currentTrip.id, text: e instanceof SwapApiError ? e.message : 'Could not undo.', warnings: [], canUndo: false } });
    } finally {
      setUndoing(false);
    }
  };

  return (
    <div className="fixed bottom-[calc(5rem+var(--voice-strip-h,0px))] lg:bottom-[calc(1rem+var(--voice-strip-h,0px))] left-1/2 -translate-x-1/2 z-40 w-[min(94vw,34rem)] space-y-1.5 pointer-events-none">
      {mine && (
        <div role="status" className="pointer-events-auto rounded-2xl bg-[#1F2522] text-white px-3 py-2 text-xs font-bold shadow-2xl space-y-1">
          <div className="flex items-center gap-2">
            <span className="min-w-0 flex-1 wrap-anywhere">{mine.text}</span>
            {mine.canUndo && (
              <button type="button" disabled={undoing} onClick={undo}
                className="shrink-0 inline-flex items-center gap-1 rounded-lg bg-white/15 px-2.5 py-1.5 min-h-[36px] press-scale disabled:opacity-50">
                <Undo2 className="w-3.5 h-3.5" /> Undo
              </button>
            )}
            <button type="button" aria-label="Dismiss" onClick={() => setSwapState({ change: null })} className="shrink-0 p-1.5"><X className="w-3.5 h-3.5" /></button>
          </div>
          {mine.warnings.map((w) => (
            <p key={`${w.slot_id}:${w.code}`} className="flex items-start gap-1.5 text-amber-300 font-semibold">
              <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5" /><span>{w.message}</span>
            </p>
          ))}
        </div>
      )}
      {bar.hasBudget && (
        <div className="pointer-events-auto rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] px-3 py-2 shadow-lg" aria-label="Budget">
          <div className="flex items-center justify-between gap-2 text-[11px] font-bold">
            <span className="text-[var(--color-text-primary)]">{inr(bar.committed)}{estimated[currentTrip.id] && <span className="text-[10px] font-semibold text-[var(--color-text-secondary)]"> est.</span>} of {inr(bar.budget)}</span>
            <span className={bar.over ? 'text-red-600' : 'text-[var(--color-primary)]'}>{bar.over ? `${inr(-bar.left)} over` : `${inr(bar.left)} left`}</span>
          </div>
          <div className="mt-1 h-1.5 w-full rounded-full bg-[var(--color-surface-elevated)] overflow-hidden" role="progressbar"
            aria-valuemin={0} aria-valuemax={100} aria-valuenow={bar.pct}>
            <div className={`h-full rounded-full transition-all duration-300 ${bar.over ? 'bg-red-500' : 'bg-[var(--color-primary)]'}`} style={{ width: `${bar.pct}%` }} />
          </div>
        </div>
      )}
    </div>
  );
};

