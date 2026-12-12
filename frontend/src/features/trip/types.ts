import type { TravelStyle, TransportPreference, DietaryPreference, ActivityInterest, BudgetLevel } from '../../auth/types';
import type { PurposeType } from './tripPurpose';

export type TripStatus = 'PLANNING' | 'UPCOMING' | 'ACTIVE' | 'COMPLETED' | 'CANCELLED' | 'ARCHIVED';
export type ItineraryStatus = 'GENERATING' | 'READY' | 'FAILED';

export interface DestinationReference {
  id?: string;
  name: string;
  city?: string;
  region?: string;
  country?: string;
  latitude?: number;
  longitude?: number;
  displayName?: string;
}

export interface CoverMedia {
  /** "" when there is no picture (provider "none"): the app shows a placeholder. */
  url: string;
  alt: string;
  /** catalog | wikipedia | pexels | none ("fallback" on older trips: ignored). */
  provider: string;
  credit?: string | null;
  creditUrl?: string | null;
}

export interface TripTraveler {
  id: string;
  userId?: string;
  name: string;
  type: 'ADULT' | 'CHILD';
  avatarUrl?: string;
}

export interface TripPreferencesSnapshot {
  travelStyles: TravelStyle[];
  transportPreferences: TransportPreference[];
  dietaryPreferences: (DietaryPreference | TripDiet)[];
  activityInterests: ActivityInterest[];
  budgetLevel?: BudgetLevel;
  snapshotVersion?: number;
  /** Set only for a trip made from a checked plan (backend/pilgrimage card). */
  planCard?: PlanCardMeta;
}

/** What a trip keeps of the checked plan it was made from (backend trip_lifecycle + plan_card_itinerary). */
export interface PlanCardMeta {
  id: string;
  version: number;
  status: string;
  lastVerified: string | null;
  nameEn: string;
  nameHi?: string;
  bookingNotes?: { text: string; officialUrl?: string | null }[];
  /** Which trip day came from the card, from the AI, or is a free day. */
  days?: { dayNumber: number; source: 'card' | 'ai' | 'free'; cardDay?: number | null }[];
  /** Per activity id: Google place_id, and whether Google could not place it. */
  stops?: Record<string, { placeId: string | null; unresolved: boolean; source: 'card' | 'ai' }>;
}

export interface TripProgress {
  totalDays: number;
  currentDay: number;
  completedActivitiesCount: number;
  totalActivitiesCount: number;
}

export interface ItineraryActivity {
  id: string;
  timeSlot: string;
  title: string;
  description?: string;
  activityType: 'SIGHTSEEING' | 'DINING' | 'RELAXATION' | 'TRANSIT';
  locationName?: string;
  latitude?: number;
  longitude?: number;
  estimatedCostInr?: number;
  bookingRequired?: boolean;
  isConfirmed?: boolean;
  isDone?: boolean;
  /** Place check (AI itineraries): Google's place id when found; null / missing = not checked (older trips too). */
  placeId?: string | null;
  verifyStatus?: PlaceVerifyStatus | null;
  /** 'open' = checked against Google's opening hours for its day and time; null / missing = no hours check (older
   *  trips, travel and generic lines). Closed places are never shown, so there is no 'closed' value. */
  hoursStatus?: HoursStatus | null;
}

export type HoursStatus = 'open';

export type PlaceVerifyStatus = 'verified' | 'not_found' | 'far';

/** Budget AI (backend/budget_rebalance.py): CUT = plan is over the budget, UPGRADE = room to spare, FITS = nothing to change. */
export type RebalanceDirection = 'CUT' | 'UPGRADE' | 'FITS';

export interface BudgetRebalanceChange {
  id: string;
  kind: 'REPLACE' | 'REMOVE';
  activityId: string;
  dayNumber: number;
  date: string;
  timeSlot: string;
  before: { title: string; locationName?: string; cost: number };
  /** null for REMOVE. verifyStatus null = not checked on Google. */
  after: {
    title: string;
    description?: string;
    locationName?: string;
    cost: number;
    verifyStatus: PlaceVerifyStatus | null;
    hoursStatus?: HoursStatus | null;
  } | null;
  /** rupees added (+) or saved (-) by this change, worked out on the server from the saved costs */
  delta: number;
  reason: string;
  recommended: boolean;
}

export interface BudgetRebalanceProposal {
  /** null when the preview could not be stored (nothing can be applied) or there is nothing to change */
  proposalId: string | null;
  direction: RebalanceDirection;
  currentBudget: number | null;
  newBudget: number;
  plannedBefore: number;
  plannedAfter: number;
  reachesTarget: boolean;
  shortfall: number;
  lockedCost: number;
  changes: BudgetRebalanceChange[];
  notes: string[];
}

export interface BudgetRebalanceApplied {
  undoId: string | null;
  applied: number;
  plannedAfter: number;
}

export interface ItineraryDay {
  id: string;
  dayNumber: number;
  date: string;
  title: string;
  summary?: string;
  activities: ItineraryActivity[];
}

export interface Itinerary {
  id: string;
  tripId: string;
  version: number;
  status: ItineraryStatus;
  providerName?: string;
  days: ItineraryDay[];
  createdAt?: string;
}

export interface Trip {
  id: string;
  userId: string;
  title: string;
  destination: DestinationReference;
  origin?: DestinationReference | null;
  coverImage?: string;
  coverMedia?: CoverMedia;
  startDate: string;
  endDate: string;
  totalDays?: number;
  travelers: TripTraveler[];
  adultsCount?: number;
  childrenCount?: number;
  budget?: TripBudget;
  /** Why the trip is made and where the traveller will mostly be (null on older trips). See tripPurpose.ts. */
  purposeType?: PurposeType | null;
  purposeText?: string | null;
  baseArea?: DestinationReference | null;
  status: TripStatus;
  itineraryStatus?: ItineraryStatus;
  tripStyle: TravelStyle[];
  transportPreferences: TransportPreference[];
  budgetLevel?: BudgetLevel;
  currency: string;
  preferencesSnapshot: TripPreferencesSnapshot;
  progress: TripProgress;
  createdAt: string;
  updatedAt: string;
}

export interface TripBudget {
  level?: BudgetLevel;
  targetAmount?: number | null;
  currency?: string;
  /** What fitting the new plan to the budget did (the server trims the plan so it costs at most the budget). */
  autoFit?: { removed: number; saved: number; fits: boolean; total: number; travel: number; over: number } | null;
  /** What an upgrade keeps for stays and everyday meals (hotels have no price in the plan); a target, never a cut. */
  reserve?: { stays: number; meals: number } | null;
}

/** POST /api/budget/check: is this amount realistic for the trip (length, group, distance)? */
export interface BudgetCheck {
  verdict: 'TOO_LOW' | 'TIGHT' | 'OK' | 'HIGH' | 'TOO_HIGH';
  ok: boolean;
  message: string;
  floor: number;
  comfortableMin: number;
  ceiling: number;
  suggestedAmount: number | null;
}

export type TripDiet = 'VEGETARIAN' | 'NON_VEGETARIAN' | 'MIXED';

export interface TripDraft {
  destination?: DestinationReference;
  origin?: DestinationReference | null;
  adultsCount?: number;
  childrenCount?: number;
  startDate?: string;
  endDate?: string;
  travelersCount?: number;
  tripStyle?: TravelStyle[];
  dietaryPreferences?: [TripDiet];
  budgetLevel?: BudgetLevel;
  customBudgetAmount?: number;
  /** A checked plan accepted by voice ("haan"); the server checks it against the destination. */
  planCardId?: string;
  /** A voice "nearby outing": a one-day trip, full or half day. Only HALF changes the plan; ignored for longer trips. */
  dayPart?: DayPart;
  purposeType?: PurposeType | null;
  purposeText?: string | null;
  baseArea?: DestinationReference | null;
  currentStep?: number;
  updatedAt?: string;
}

export type DayPart = 'HALF' | 'FULL';

export interface CreateTripPayload {
  clientRequestId?: string;
  title?: string;
  destination: DestinationReference;
  origin?: DestinationReference | null;
  startDate: string;
  endDate: string;
  adultsCount: number;
  childrenCount: number;
  tripStyle?: TravelStyle[];
  dietaryPreferences?: [TripDiet];
  budgetAmount: number;
  planCardId?: string;
  /** Sent only when HALF (a one-day outing); the server ignores it for any longer trip. */
  dayPart?: DayPart;
  purposeType?: PurposeType | null;
  purposeText?: string | null;
  baseArea?: DestinationReference | null;
}

export type PackageItemStatus = 'RECOMMENDED' | 'SELECTED' | 'PENDING' | 'CONFIRMED' | 'CANCELLED';

export interface TripStay {
  id: string;
  tripId: string;
  activityId?: string;
  hotelName: string;
  locationName: string;
  checkInDate: string;
  checkOutDate: string;
  nights: number;
  pricePerNight: number;
  totalPrice: number;
  status: PackageItemStatus;
  confirmationCode?: string;
  createdAt: string;
  updatedAt?: string;
}

export interface TripTransport {
  id: string;
  tripId: string;
  activityId?: string;
  transportType: 'CAB' | 'FLIGHT' | 'TRAIN' | 'BUS' | 'RENTAL';
  providerName: string;
  pickupLocation: string;
  dropoffLocation: string;
  pickupTime: string;
  estimatedFare: number;
  status: PackageItemStatus;
  bookingReference?: string;
  createdAt: string;
  updatedAt?: string;
}

export interface TripExpense {
  id: string;
  tripId: string;
  activityId?: string;
  title: string;
  amount: number;
  category: 'Transport' | 'Hotel' | 'Food' | 'Activities' | 'Shopping' | 'Other';
  paidBy: string;
  isSplit: boolean;
  createdAt: string;
}
