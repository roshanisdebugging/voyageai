import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Check, RefreshCw } from 'lucide-react';
import { useAuth } from '../../auth/AuthContext';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchPlans, fetchPlanStatus } from '../../store/reducers/billingSlice';
import {
  BillingError, cancelChange, cancelPlan, changePlan, subscribe, verifyPayment,
  type Plan, type PlanStatus,
} from '../../services/billingApi';
import { openCheckout } from '../../services/razorpayCheckout';
import { BottomSheet } from '../common/BottomSheet';
import { SAME_PLAN_MESSAGE, formatDate, formatPrice, planAction, planPerks, usageLine } from './upgradeModel';

const CARD = 'd-card rounded-3xl border border-(--color-border) bg-(--color-surface) p-5 space-y-3';
const PRIMARY = 'min-h-11 w-full rounded-xl bg-(--color-primary) px-4 text-sm font-bold text-white dark:text-zinc-950 disabled:opacity-50';
const SOFT = 'min-h-11 w-full rounded-xl border border-(--color-border) bg-(--color-surface-elevated) px-4 text-sm font-bold text-(--color-text-primary) disabled:opacity-50';
// The same green as the "Navigate / Get Directions" button (PlaceDetailSheet).
const GREEN = 'bg-[#355F58] dark:bg-(--color-primary)';
const GREEN_BOX = `min-h-11 w-full rounded-xl ${GREEN} px-4 text-sm font-bold text-white dark:text-zinc-950 cursor-not-allowed`;
const GREEN_PILL = `inline-block rounded-full ${GREEN} px-3 py-1 text-xs font-bold text-white dark:text-zinc-950`;
const POLL_MS = 2000;
const POLL_TRIES = 10;

type Confirm = { kind: 'change'; plan: Plan } | { kind: 'cancel' } | null;

export const UpgradePage: React.FC = () => {
  const dispatch = useAppDispatch();
  const { authUser, userProfile } = useAuth();
  const { data: plans, status, error, statusError, statusFresh } = useAppSelector((s) => s.billing);

  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState<Confirm>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [cardNote, setCardNote] = useState<{ code: string; text: string } | null>(null);
  const [billingOff, setBillingOff] = useState(false);
  const alive = useRef(true);

  const load = useCallback(() => {
    void dispatch(fetchPlans());
    void dispatch(fetchPlanStatus());
  }, [dispatch]);

  useEffect(() => {
    alive.current = true;
    load();
    return () => {
      alive.current = false;
    };
  }, [load]);

  const fail = (e: unknown, code = '') => {
    if (e instanceof BillingError && e.status === 503) {
      setBillingOff(true);
      setNotice(e.message);
      return;
    }
    const text = e instanceof BillingError && e.status === 400 && /already on that plan/i.test(e.message)
      ? SAME_PLAN_MESSAGE
      : e instanceof Error ? e.message : 'Something went wrong. Please try again.';
    if (code) setCardNote({ code, text });
    else setNotice(text);
  };

  /** The webhook is what confirms a payment, so ask until the status shows it. */
  const waitFor = async (done: (s: PlanStatus) => boolean) => {
    setNotice('Receiving confirmation…');
    for (let attempt = 0; attempt < POLL_TRIES && alive.current; attempt += 1) {
      const result = await dispatch(fetchPlanStatus());
      if (fetchPlanStatus.fulfilled.match(result) && done(result.payload)) {
        setNotice(null);
        return;
      }
      await new Promise((resolve) => setTimeout(resolve, POLL_MS));
    }
    setNotice('Still waiting for confirmation from Razorpay. Check back in a minute.');
  };

  const pay = async (plan: Plan, change: boolean) => {
    setConfirm(null);
    setBusy(true);
    setNotice(null);
    setCardNote(null);
    try {
      const result = await (change ? changePlan : subscribe)(plan.code);
      const payment = await openCheckout({
        keyId: result.key_id,
        subscriptionId: result.gateway_subscription_id,
        description: `${plan.name} · ${formatPrice(plan)}`,
        prefill: { name: userProfile?.firstName, email: authUser?.email },
      });
      if (!payment) return;
      // A failed check isn't a failed payment: keep waiting for the webhook.
      await verifyPayment(payment).catch(() => undefined);
      await waitFor((s) => (change ? s.scheduled_plan_code === plan.code : s.plan_code === plan.code && s.status !== 'FREE'));
    } catch (e) {
      fail(e, plan.code);
    } finally {
      setBusy(false);
    }
  };

  const run = async (action: () => Promise<unknown>) => {
    setConfirm(null);
    setBusy(true);
    setNotice(null);
    setCardNote(null);
    try {
      await action();
      await dispatch(fetchPlanStatus());
    } catch (e) {
      fail(e);
    } finally {
      setBusy(false);
    }
  };

  const loadError = error || statusError;
  const waiting = busy || !statusFresh;     // a saved plan is shown at once but must not be acted on
  if (!status || plans.length === 0) {
    return (
      <div className="mx-auto w-full max-w-xl p-6 text-center">
        {loadError ? (
          <div className="space-y-3">
            <p role="alert" className="text-sm text-(--color-text-secondary)">{loadError}</p>
            <button type="button" onClick={load} className={SOFT}>Retry</button>
          </div>
        ) : (
          <RefreshCw className="mx-auto size-8 animate-spin text-(--color-primary)" aria-label="Loading plans" />
        )}
      </div>
    );
  }

  const ending = status.status === 'CANCELLED' || status.cancel_at_period_end;
  const end = status.current_period_end ? formatDate(status.current_period_end) : null;
  const scheduled = plans.find((p) => p.code === status.scheduled_plan_code);
  const standing = status.complimentary
    ? end ? `Complimentary until ${end}` : 'Complimentary, never expires'
    : status.status === 'FREE' ? 'Free'
    : scheduled ? `Ends on ${end}, then ${scheduled.name} starts`
    : ending ? `Ends on ${end}`
    : end ? `Renews on ${end}` : 'Active';

  return (
    <div className="mx-auto w-full min-w-0 max-w-xl space-y-5 px-4 pt-4 pb-44 lg:max-w-4xl lg:pb-24 animate-fadeIn">
      <h1 className="text-2xl font-extrabold text-(--color-text-primary)">Upgrade</h1>

      {loadError && (
        <p role="alert" className="flex items-center justify-between gap-3 rounded-2xl border border-(--color-border) bg-(--color-surface) p-4 text-sm text-(--color-text-secondary)">
          <span>{loadError} Showing what we saved.</span>
          <button type="button" onClick={load} className="shrink-0 font-bold text-(--color-primary)">Retry</button>
        </p>
      )}

      {status.failure_message && (
        <p role="alert" className="rounded-2xl border border-(--color-danger) bg-(--color-surface) p-4 text-sm font-semibold text-(--color-text-primary)">
          {status.failure_message}
        </p>
      )}
      {notice && (
        <p role="status" className="rounded-2xl border border-(--color-border) bg-(--color-surface) p-4 text-sm font-semibold text-(--color-text-primary)">
          {notice}
        </p>
      )}

      <section aria-label="Your plan" className={CARD}>
        <div>
          <p className="text-xs font-semibold text-(--color-text-secondary)">Your plan</p>
          <h2 className="text-lg font-extrabold text-(--color-text-primary)">{status.plan_name}</h2>
          <p className={`${GREEN_PILL} mt-1`}>{standing}</p>
        </div>
        {(['trips', 'chat_messages'] as const).map((key) => {
          const usage = status.usage[key];
          if (!usage) return null;
          const percent = usage.limit ? Math.min(100, (usage.used / usage.limit) * 100) : 0;
          return (
            <div key={key} className="space-y-1">
              <p className="text-xs font-semibold text-[#355F58] dark:text-(--color-primary)">{usageLine(key, usage)}</p>
              <div className="h-2 overflow-hidden rounded-full bg-(--color-surface-elevated)" aria-hidden="true">
                <div className={`h-full rounded-full ${GREEN}`} style={{ width: `${percent}%` }} />
              </div>
            </div>
          );
        })}
        {!status.complimentary && status.scheduled_plan_code && (
          <button type="button" disabled={waiting} onClick={() => run(cancelChange)} className={SOFT}>Cancel switch</button>
        )}
        {!status.complimentary && status.status === 'ACTIVE' && !status.cancel_at_period_end && (
          <button type="button" disabled={waiting} onClick={() => setConfirm({ kind: 'cancel' })} className={SOFT}>Cancel plan</button>
        )}
      </section>

      <div className="grid gap-4 lg:grid-cols-3">
        {plans.filter((p) => p.billing_interval !== 'NONE').map((plan) => {
          const action = planAction(plan, status);
          const off = billingOff && action.kind !== 'current';
          return (
            <section key={plan.code} aria-label={plan.name} className={`${CARD} flex flex-col`}>
              <div>
                <h2 className="text-base font-extrabold text-(--color-text-primary)">{plan.name}</h2>
                <p className="text-sm font-bold text-(--color-primary)">{formatPrice(plan)}</p>
              </div>
              <ul className="flex-1 space-y-1.5">
                {planPerks(plan).map((perk) => (
                  <li key={perk} className="flex items-start gap-2 text-sm text-(--color-text-secondary)">
                    <Check className="mt-0.5 size-4 shrink-0 text-(--color-primary)" aria-hidden="true" />
                    {perk}
                  </li>
                ))}
              </ul>
              {action.kind !== 'none' && (
                <button
                  type="button"
                  disabled={waiting || off || action.kind === 'scheduled' || action.kind === 'unavailable'}
                  className={off ? GREEN_BOX : action.kind === 'subscribe' || action.kind === 'switch' || action.kind === 'next' ? PRIMARY : SOFT}
                  onClick={() => {
                    if (action.kind === 'current') setCardNote({ code: plan.code, text: SAME_PLAN_MESSAGE });
                    else if (action.kind === 'subscribe') void pay(plan, false);
                    else setConfirm({ kind: 'change', plan });
                  }}
                >
                  {off ? 'Coming soon' : action.label}
                </button>
              )}
              {cardNote?.code === plan.code && (
                <p role="alert" className="text-sm font-semibold text-(--color-text-primary)">{cardNote.text}</p>
              )}
            </section>
          );
        })}
      </div>

      <BottomSheet
        isOpen={confirm !== null}
        onClose={() => setConfirm(null)}
        title={confirm?.kind === 'cancel' ? 'Cancel plan?' : 'Change plan'}
        height="half"
      >
        {confirm && (
          <div className="space-y-3 p-5">
            <p className="text-sm text-(--color-text-secondary)">
              {confirm.kind === 'cancel'
                ? `You keep ${status.plan_name} until ${end}. It won't renew.`
                : `Your new plan starts on ${end}. You keep ${status.plan_name} until then.`}
            </p>
            <button
              type="button"
              className={PRIMARY}
              onClick={() => (confirm.kind === 'cancel' ? run(cancelPlan) : pay(confirm.plan, true))}
            >
              {confirm.kind === 'cancel' ? 'Cancel plan' : 'Continue to payment'}
            </button>
            <button type="button" className={SOFT} onClick={() => setConfirm(null)}>
              {confirm.kind === 'cancel' ? 'Keep plan' : 'Not now'}
            </button>
          </div>
        )}
      </BottomSheet>
    </div>
  );
};
