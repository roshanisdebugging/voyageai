/**
 * The trip wizard's values as one object, and the two steps that move them (used by TripCreationWizard.tsx and, in
 * tests, by the same code the wizard runs):
 * - applyDraftToState: a TripDraft (voice prefill / an unfinished draft) -> the wizard's values
 * - buildCreateTripPayload: the wizard's values -> the createTrip payload sent on Proceed
 */
import type { TravelStyle } from '../../auth/types';
import { isPurposeType, purposePayload, type PurposeType } from './tripPurpose';
import type { CreateTripPayload, DayPart, DestinationReference, TripDiet, TripDraft } from './types';

export function defaultTripDiet(saved: readonly string[] = []): TripDiet {
  if (saved.includes('MIXED')) return 'MIXED';
  const veg = saved.some(value => ['VEGETARIAN', 'VEGAN', 'JAIN'].includes(value));
  const nonVeg = saved.includes('NON_VEGETARIAN');
  if (veg && !nonVeg) return 'VEGETARIAN';
  if (nonVeg && !veg) return 'NON_VEGETARIAN';
  return 'MIXED';
}

export interface WizardState {
  destination: DestinationReference | null;
  origin: DestinationReference | null;
  startDate: string;
  endDate: string;
  adults: number;
  children: number;
  styles: TravelStyle[];
  diet: TripDiet;
  budgetAmount: number;
  planCardId: string | undefined;
  dayPart: DayPart | undefined;
  purposeType: PurposeType | null;
  purposeText: string;
  baseArea: DestinationReference | null;
}

const addDays = (dateStr: string, days: number) => {
  const base = new Date(`${dateStr}T00:00:00`);
  const valid = isNaN(base.getTime()) ? new Date() : base;
  valid.setDate(valid.getDate() + days);
  return `${valid.getFullYear()}-${String(valid.getMonth() + 1).padStart(2, '0')}-${String(valid.getDate()).padStart(2, '0')}`;
};

/** A draft's values over the current ones; a field the draft doesn't carry keeps its current value. */
export function applyDraftToState(state: WizardState, d: TripDraft, todayStr: string): WizardState {
  const next = { ...state };
  if (d.destination) next.destination = d.destination;
  if (d.origin !== undefined) next.origin = d.origin || null;
  if (d.startDate && d.startDate >= todayStr) {
    next.startDate = d.startDate;
    next.endDate = d.endDate && d.endDate >= d.startDate ? d.endDate : addDays(d.startDate, 3);
  }
  if (d.adultsCount != null) next.adults = Math.max(1, d.adultsCount);
  else if (d.travelersCount != null) next.adults = Math.max(1, d.travelersCount);
  if (d.childrenCount != null) next.children = Math.max(0, d.childrenCount);
  if (d.dietaryPreferences?.length) next.diet = defaultTripDiet(d.dietaryPreferences);
  if (d.tripStyle) next.styles = d.tripStyle;
  if (d.customBudgetAmount) next.budgetAmount = d.customBudgetAmount;
  next.planCardId = d.planCardId;
  next.dayPart = d.dayPart === 'HALF' || d.dayPart === 'FULL' ? d.dayPart : undefined;
  if (d.purposeType !== undefined) next.purposeType = isPurposeType(d.purposeType) ? d.purposeType : null;
  if (d.purposeText !== undefined) next.purposeText = d.purposeText || '';
  if (d.baseArea !== undefined) next.baseArea = d.baseArea || null;
  return next;
}

/** What Proceed sends (TripContext.createTrip -> trips:create / POST /api/trips -> create_trip_for_user). */
export function buildCreateTripPayload(s: WizardState & { destination: DestinationReference }): CreateTripPayload {
  return {
    destination: s.destination,
    origin: s.origin,
    startDate: s.startDate,
    endDate: s.endDate,
    adultsCount: s.adults,
    childrenCount: s.children,
    tripStyle: s.styles,
    dietaryPreferences: [s.diet ?? 'MIXED'],
    budgetAmount: s.budgetAmount,
    ...(s.planCardId ? { planCardId: s.planCardId } : {}),
    ...(s.dayPart === 'HALF' ? { dayPart: 'HALF' as const } : {}),
    ...(s.purposeType ? purposePayload(s.purposeType, s.purposeText, s.baseArea) : {}),
  };
}
