import type { Plan, PlanLimit, PlanStatus, Usage } from '../../services/billingApi';
import { parsePlanLimit } from '../../services/billingApi';

export const SAME_PLAN_MESSAGE = "Can't choose the same plan :)";
export const TOO_FAST_MESSAGE = "You're sending messages too fast. Try again in a minute.";

export function formatDate(iso: string, withYear = true): string {
  return new Intl.DateTimeFormat('en-GB', {
    day: 'numeric', month: 'short', ...(withYear ? { year: 'numeric' } : {}), timeZone: 'Asia/Kolkata',
  }).format(new Date(iso));
}

export function formatPrice(plan: Plan): string {
  if (plan.amount_minor === 0) return 'Free';
  const inr = plan.currency === 'INR';
  const amount = new Intl.NumberFormat(inr ? 'en-IN' : 'en-US', {
    style: 'currency', currency: plan.currency, maximumFractionDigits: plan.amount_minor % 100 ? 2 : 0, minimumFractionDigits: 0,
  }).format(plan.amount_minor / 100);
  const per = plan.billing_interval === 'YEARLY' ? ' / year' : plan.billing_interval === 'MONTHLY' ? ' / month' : '';
  return `${amount}${per}${inr ? '' : ' · cards only'}`;
}

export function planPerks(plan: Plan): string[] {
  const f = plan.features;
  const count = (key: string, noun: string) => {
    const feature = f[key];
    if (!feature) return null;
    const per = feature.reset_period === 'MONTHLY' ? ' a month' : '';
    return feature.limit === null ? `Unlimited ${noun}` : `${feature.limit} ${noun}${per}`;
  };
  const days = f.trip_max_days?.limit;
  return [
    count('trips', 'trips'),
    count('chat_messages', 'chat messages'),
    days ? `Trips up to ${days} days` : null,
    f.place_details?.enabled ? 'Place ratings and opening hours' : null,
  ].filter((line): line is string => Boolean(line));
}

export type PlanActionKind = 'current' | 'subscribe' | 'switch' | 'next' | 'scheduled' | 'unavailable' | 'none';

/** What a paid plan's card offers. `label` is empty when there is no button. */
export function planAction(plan: Plan, status: PlanStatus): { kind: PlanActionKind; label: string } {
  const mine = status.status !== 'FREE' && status.plan_code === plan.code;
  const ending = status.status === 'CANCELLED' || status.cancel_at_period_end;
  const end = status.current_period_end ? formatDate(status.current_period_end) : null;

  if (status.complimentary) return mine ? { kind: 'current', label: 'Your plan' } : { kind: 'none', label: '' };
  if (status.scheduled_plan_code === plan.code) {
    const start = status.scheduled_start_at ? formatDate(status.scheduled_start_at) : end;
    return { kind: 'scheduled', label: start ? `Starts on ${start}` : 'Scheduled' };
  }
  if (mine && (!ending || status.scheduled_plan_code)) return { kind: 'current', label: 'Your plan' };
  if (status.scheduled_plan_code) return { kind: 'none', label: '' };
  if (!plan.purchasable) return { kind: 'unavailable', label: 'Coming soon' };
  if (status.status === 'FREE') return { kind: 'subscribe', label: 'Subscribe' };
  if (ending) return { kind: 'next', label: end ? `Start on ${end}` : 'Choose next' };
  return { kind: 'switch', label: end ? `Switch on ${end}` : 'Switch' };
}

export function usageLine(key: 'trips' | 'chat_messages', usage: Usage): string {
  const noun = key === 'trips' ? 'trips' : 'messages';
  if (usage.limit === null) return `${usage.used} ${noun} used`;
  const resets = usage.resets_at ? ` · resets ${formatDate(usage.resets_at, false)}` : '';
  return `${usage.used} of ${usage.limit} ${noun}${resets}`;
}

/** What the user reads when a limit is hit. Never names a plan. */
export function limitMessage(limit: PlanLimit): string {
  const counted = { trips: 'trips', chat_messages: 'chat messages' }[limit.feature];
  if (counted) {
    const what = limit.resets_at ? `${counted} this month` : `free ${counted}`;
    return `You ran out of ${limit.resets_at ? what : `your ${what}`}. Upgrade to access more usage!`;
  }
  if (limit.feature === 'trip_max_days') {
    return `Your plan allows trips of up to ${limit.limit} days. Upgrade to access longer trips!`;
  }
  return "You've reached your plan's limit. Upgrade to access more usage!";
}

export interface LimitNotice { message: string; upgrade: boolean }

/** The notice for a refused request: a plan limit, or sending too fast. Null for any other failure. */
export function limitNotice(status: number | undefined, body: unknown): LimitNotice | null {
  if (status === 429) return { message: TOO_FAST_MESSAGE, upgrade: false };
  const limit = status === 402 ? parsePlanLimit(status, body) : null;
  return limit ? { message: limitMessage(limit), upgrade: true } : null;
}
