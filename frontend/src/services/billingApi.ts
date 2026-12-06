import { fetchWithAuth, getApiBaseUrl } from '../config/apiConfig';

export interface PlanFeature { kind: 'COUNTER' | 'CAP' | 'FLAG'; enabled: boolean; limit: number | null; reset_period: string }
export interface Plan {
  code: string;
  name: string;
  amount_minor: number;
  currency: string;
  billing_interval: 'NONE' | 'MONTHLY' | 'YEARLY';
  purchasable: boolean;
  features: Record<string, PlanFeature>;
}
export interface Usage { used: number; limit: number | null; resets_at: string | null }
export interface PlanStatus {
  plan_code: string;
  plan_name: string;
  status: 'FREE' | 'ACTIVE' | 'CANCELLED';
  current_period_end: string | null;
  cancel_at_period_end: boolean;
  complimentary: boolean;
  scheduled_plan_code: string | null;
  scheduled_start_at: string | null;
  failure_message: string | null;
  usage: Partial<Record<'trips' | 'chat_messages', Usage>>;
}
export interface SubscribeResult { gateway_subscription_id: string; key_id: string; plan_code: string }
export interface VerifyPayload { razorpay_payment_id: string; razorpay_subscription_id: string; razorpay_signature: string }
export interface PlanLimit { feature: string; limit: number; used: number; resets_at: string | null; detail: string }

export class BillingError extends Error {
  status: number;
  constructor(status: number, detail: string) {
    super(detail);
    this.name = 'BillingError';
    this.status = status;
  }
}

export class PlanLimitError extends Error {
  limit: PlanLimit;
  constructor(limit: PlanLimit) {
    super(limit.detail);
    this.name = 'PlanLimitError';
    this.limit = limit;
  }
}

/** The server's 402 PLAN_LIMIT body, or null for anything else. */
export function parsePlanLimit(status: number, body: unknown): PlanLimit | null {
  if (status !== 402 || !body || typeof body !== 'object') return null;
  const b = body as Record<string, unknown>;
  if (b.code !== 'PLAN_LIMIT' || typeof b.feature !== 'string') return null;
  return {
    feature: b.feature,
    limit: Number(b.limit) || 0,
    used: Number(b.used) || 0,
    resets_at: typeof b.resets_at === 'string' ? b.resets_at : null,
    detail: typeof b.detail === 'string' ? b.detail : "You've reached your plan's limit.",
  };
}

async function call<T>(path: string, body?: unknown, method = 'POST'): Promise<T> {
  const res = await fetchWithAuth(`${getApiBaseUrl()}/api/billing/${path}`, {
    method,
    ...(body ? { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => null);
    throw new BillingError(res.status, typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Please try again.');
  }
  return res.json() as Promise<T>;
}

export const getPlans = () => call<Plan[]>('plans', undefined, 'GET');
export const getStatus = () => call<PlanStatus>('status', undefined, 'GET');
export const subscribe = (code: string) => call<SubscribeResult>('subscribe', { plan_code: code });
export const changePlan = (code: string) => call<SubscribeResult>('change-plan', { plan_code: code });
export const verifyPayment = (payload: VerifyPayload) => call<PlanStatus>('verify', payload);
export const cancelPlan = () => call<PlanStatus>('cancel');
export const cancelChange = () => call<PlanStatus>('change-plan/cancel');
