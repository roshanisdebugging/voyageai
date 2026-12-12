// Primary Navigation
export type NavTab = 'home' | 'trips' | 'explore' | 'guide';

// Trip sub-views (accessed via Trip Tools / Package detail)
export type TripView = 'home' | 'timeline' | 'map' | 'reservations' | 'expenses' | 'guide' | 'food' | 'rides';

// UI State vs Product State
export type AppUIState = 'ready' | 'loading' | 'error';
export type TripStatus = 'none' | 'planning' | 'upcoming' | 'active' | 'completed';

export interface SwapActivityPayload {
  tripId: string;
  itineraryId?: string;
  dayId?: string;
  activityId: string;
  selectedDay?: number | string;
  activityName: string;
  activityDescription?: string;
  activityTime?: string;
  duration?: string;
  locationName?: string;
  latitude?: number;
  longitude?: number;
  estimatedCost?: number;
  destination?: string;
}

export interface NavigationTarget {
  activityId?: string;
  title: string;
  locationName: string;
  coordinates: [number, number];
  dayNumber?: number;
  tripTitle?: string;
}

export interface MapFocusTarget {
  id: string;
  name: string;
  category?: string;
  coordinates: [number, number]; // [lat, lng]
  zoom?: number;
  highlight?: boolean;
  address?: string;
  /** Voice look-ups: show it like a map search result (pin + "X km from you"). */
  pin?: boolean;
  /** Voice "Hawa Mahal ke paas restaurant": these places replace the map's nearby places until cleared. */
  results?: {
    title: string;
    places: { name: string; lat: number; lng: number; placeId?: string; checkMenu?: boolean; rating?: number; address?: string; category?: string }[];
  };
}

export interface EventItem {
  id: string;
  title: string;
  date: string;
  time: string;
  location: string;
  coordinates: [number, number];
  category: string;
  /** Set by the server (Google place photo proxy, Wikimedia or Pexels); null = show the placeholder. */
  image: string | null;
  price: number;
  description: string;
  tag?: string;
  photoSource?: string | null;
  photoCredit?: string | null;
  photoCreditUrl?: string | null;
  placeId?: string;
}

export interface ActivityItem {
  checkMenu?: boolean;
  id: string;
  time: string;
  duration: string;
  title: string;
  category: 'flight' | 'cab' | 'hotel' | 'food' | 'beach' | 'culture' | 'nightlife' | 'activity' | 'Adventure' | 'Heritage' | 'Culinary' | 'Sights' | string;
  location: string;
  coordinates: [number, number];
  cost: number;
  description: string;
  photos: string[];
  bookingRef?: string;
  isBooked?: boolean;
  isCompleted?: boolean;
  tag?: string;
  rating?: number;
  photoSource?: string | null;
  photoCredit?: string | null;
  photoCreditUrl?: string | null;
  placeId?: string;
}

export interface ItineraryDay {
  dayNumber: number;
  date: string;
  title: string;
  tagline?: string;
  activities: ActivityItem[];
}

export interface Booking {
  id: string;
  type: 'hotel' | 'flight' | 'train' | 'cab' | 'activity' | 'restaurant';
  title: string;
  status: 'confirmed' | 'pending' | 'cancelled' | 'in-transit';
  dateTime: string;
  location: string;
  confirmationCode: string;
  amount: number;
  paymentStatus: 'paid' | 'pay-at-venue' | 'refunded';
  details: Record<string, string>;
  image?: string;
}

export interface Expense {
  id: string;
  title: string;
  amount: number;
  category: 'Transport' | 'Hotel' | 'Food' | 'Activities' | 'Shopping' | 'Other';
  date: string;
  paidBy: string;
  isSplit: boolean;
  splitWith?: string[];
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  time: string;
  type: 'reminder' | 'cab' | 'weather' | 'booking' | 'ai';
  read: boolean;
}

export interface Trip {
  id: string;
  destination: string;
  dates: string;
  status: TripStatus;
  travellersCount: number;
  budgetTotal: number;
  budgetSpent: number;
  coverImage?: string;
  tagline?: string;
  currentDay?: number;
  totalDays?: number;
  inclusions?: {
    hotelName: string;
    hotelNights: number;
    transfers: string;
    activitiesCount: number;
    diningCount: number;
  };
  weather: {
    temp: number;
    condition: string;
    icon: string;
  };
  itinerary: ItineraryDay[];
}
