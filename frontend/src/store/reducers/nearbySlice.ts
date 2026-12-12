import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';
import { getApiBaseUrl, getAuthHeaders } from '../../config/apiConfig';
import { CACHE_TTL } from '../cache/cacheTypes';
import { resetAllCaches } from '../cache/globalActions';

export interface Place {
  id: string;
  name: string;
  category: string;
  latitude: number;
  longitude: number;
  rating?: number;
  is_mock?: boolean;
  _isMock?: boolean;
  distanceMeters?: number;
  address?: string;
  description?: string;
  [key: string]: any;
}

export interface NearbyParams {
  lat: number;
  lng: number;
  radius?: number;
  force?: boolean;
  tripId?: string;
  dietKey?: string;
}

export const calculateDistanceKm = (lat1: number, lon1: number, lat2: number, lon2: number): number => {
  const p = 0.017453292519943295; // Math.PI / 180
  const c = Math.cos;
  const a = 0.5 - c((lat2 - lat1) * p) / 2 +
            c(lat1 * p) * c(lat2 * p) * (1 - c((lon2 - lon1) * p)) / 2;
  return 12742 * Math.asin(Math.sqrt(a));
};

export const fetchNearbyPlaces = createAsyncThunk(
  'nearby/fetchPlaces',
  async ({ lat, lng, radius = 5000, tripId }: NearbyParams, { rejectWithValue }) => {
    try {
      const baseUrl = getApiBaseUrl();
      const url = `${baseUrl}/api/tour-guide/nearby`;
      const res = await axios.get(url, {
        params: { lat, lng, radius, trip_id: tripId },
        withCredentials: true,
        headers: getAuthHeaders(),
      });
      return {
        places: res.data.places || [],
        center: res.data.center || { latitude: lat, longitude: lng },
        radius_m: res.data.radius_m || radius,
      };
    } catch (err: any) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to fetch nearby spots');
    }
  },
  {
    // Guard: Skip network call if user is within 500m of previous fetched center
    condition: ({ lat, lng, force, dietKey }: NearbyParams, { getState }: any) => {
      if (force) return true;
      const { nearby } = getState() as { nearby: NearbyState };
      if (nearby.dietKey !== dietKey) return true;
      if (nearby.loading) return false;

      if (nearby.center && nearby.places.length > 0) {
        const distKm = calculateDistanceKm(
          nearby.center.latitude,
          nearby.center.longitude,
          lat,
          lng
        );
        // Near the last center AND still fresh -> reuse. Stale data refetches even if the user hasn't moved.
        const fresh = nearby.lastFetchedAt !== null && Date.now() - nearby.lastFetchedAt < CACHE_TTL.nearby;
        if (distKm < 0.5 && fresh) return false;
      }
      return true;
    },
  }
);

export interface NearbyState {
  dietKey?: string;
  requestId?: string;
  places: Place[];
  center: { latitude: number; longitude: number } | null;
  radius_m: number;
  loading: boolean;
  error: string | null;
  lastFetchedAt: number | null;
}

const initialState: NearbyState = {
  places: [],
  center: null,
  radius_m: 5000,
  loading: false,
  error: null,
  lastFetchedAt: null,
};

export const nearbySlice = createSlice({
  name: 'nearby',
  initialState,
  reducers: {
    clearNearby: (state) => {
      state.places = [];
      state.center = null;
      state.error = null;
      state.lastFetchedAt = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(resetAllCaches, () => initialState)
      .addCase(fetchNearbyPlaces.pending, (state, action) => {
        if (state.dietKey !== action.meta.arg.dietKey) state.places = [];
        state.dietKey = action.meta.arg.dietKey;
        state.requestId = action.meta.requestId;
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchNearbyPlaces.fulfilled, (state, action) => {
        if (action.meta.requestId !== state.requestId) return;
        state.loading = false;
        state.places = action.payload.places;
        state.center = action.payload.center;
        state.radius_m = action.payload.radius_m;
        state.error = null;
        state.lastFetchedAt = Date.now();
      })
      .addCase(fetchNearbyPlaces.rejected, (state, action) => {
        if (action.meta.requestId !== state.requestId) return;
        state.loading = false;
        state.error = typeof action.payload === 'string' ? action.payload : 'Failed to fetch nearby places';
      });
  },
});

export const { clearNearby } = nearbySlice.actions;
export default nearbySlice.reducer;
