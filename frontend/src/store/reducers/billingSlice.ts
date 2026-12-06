import { createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import { getPlans, getStatus, type Plan, type PlanStatus } from '../../services/billingApi';
import { createCacheSlice } from '../cache/createCacheSlice';
import { CACHE_TTL, shouldFetch, type CacheState } from '../cache/cacheTypes';
import { STALE, getCacheEpoch } from '../cache/epoch';

/** `data` holds the plan catalogue; `status` is the signed-in user's plan. Both are saved in the browser and shown
 *  at once; `statusFresh` is true only once this visit's answer has arrived, and the pay buttons wait for it. */
type Extra = { status: PlanStatus | null; statusError: string | null; statusFresh: boolean };
export type BillingState = CacheState<Plan> & Extra;
type ThunkCfg = { state: { billing: BillingState }; rejectValue: string };

const errMsg = (e: unknown, fallback: string) => (e instanceof Error && e.message ? e.message : fallback);

export const fetchPlans = createAsyncThunk<Plan[], void, ThunkCfg>(
  'billing/fetchPlans',
  async (_arg, { rejectWithValue }) => {
    const epoch = getCacheEpoch();
    try {
      const plans = await getPlans();
      return epoch === getCacheEpoch() ? plans : rejectWithValue(STALE);
    } catch (e) {
      return rejectWithValue(errMsg(e, "Couldn't load the plans"));
    }
  },
  { condition: (_arg, { getState }) => shouldFetch(getState().billing, CACHE_TTL.billing) },
);

/** Always asks the server: the plan changes behind our back (webhooks). */
export const fetchPlanStatus = createAsyncThunk<PlanStatus, void, ThunkCfg>(
  'billing/fetchStatus',
  async (_arg, { rejectWithValue }) => {
    const epoch = getCacheEpoch();
    try {
      const status = await getStatus();
      return epoch === getCacheEpoch() ? status : rejectWithValue(STALE);
    } catch (e) {
      return rejectWithValue(errMsg(e, "Couldn't load your plan"));
    }
  },
);

const { slice } = createCacheSlice<Plan, Extra>()({
  name: 'billing',
  selectId: (p) => p.code,
  extraInitialState: { status: null, statusError: null, statusFresh: false },
  extraReducers: (builder) => {
    builder
      .addCase(fetchPlans.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchPlans.fulfilled, (state, action: PayloadAction<Plan[]>) => {
        state.loading = false;
        state.isInitialized = true;
        state.data = action.payload;
        state.lastFetchedAt = Date.now();
      })
      .addCase(fetchPlans.rejected, (state, action) => {
        if (action.payload === STALE) return;
        state.loading = false;
        state.error = action.payload || "Couldn't load the plans";
      })
      .addCase(fetchPlanStatus.fulfilled, (state, action) => {
        state.status = action.payload;
        state.statusError = null;
        state.statusFresh = true;
      })
      .addCase(fetchPlanStatus.rejected, (state, action) => {
        if (action.payload === STALE) return;
        state.statusError = action.payload || "Couldn't load your plan";
      });
  },
});

export const billingSlice = slice;
export default slice.reducer;
