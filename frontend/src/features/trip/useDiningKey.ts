import { useAuth } from '../../auth/AuthContext';
import type { Trip } from './types';

/** Invalidate personalized results when the account, active trip or fallback preference changes. */
export function useDiningKey(trip: Trip | null) {
  const { authUser, userPreferences } = useAuth();
  const saved = trip?.preferencesSnapshot?.dietaryPreferences;
  const preferences = saved?.length ? saved : userPreferences?.dietaryPreferences;
  return JSON.stringify([authUser?.id, trip?.id, preferences]);
}
