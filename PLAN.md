# Subscription plan, phase by phase

Living document: update it as phases move. Branch: `payment`.

| Phase | Goal | Status |
|---|---|---|
| 0 | Payment tables and plan catalogue exist | Code done; Postgres check not run |
| 1 | Subscribe, switch, cancel and webhooks (Razorpay test mode) | Code done; test-mode run pending |
| 2 | Enforce plan limits | Code done, switched off; Postgres check not run |
| 3 | Frontend | Code done; manual test-mode run pending |
| 4 | Fewer database round trips (speed) | Code done; not committed |
| 5 | Reconcile and hardening | Not started |

## Decisions
- Auto-renew with Razorpay Subscriptions (UPI AutoPay, card, eMandate).
- No grace period. A failed renewal ends paid access, we stop Razorpay's retries, and the user is told why.
- A plan switch starts at the end of the current period.
- The old plan is cancelled only after the new mandate is approved.
- Guests cannot subscribe.
- Prices include GST. Invoices come later.
- Refunds are done by hand in the Razorpay dashboard.
- Plans are database rows keyed by `code`, so names and tiers can change.

## Plans
****
| code | name | price | trips | max days per trip | chat messages | place details |
|---|---|---|---|---|---|---|
| FREE_TRIAL | Free trial | ₹0 | 5 lifetime | 3 | 100 lifetime | off |
| STANDARD_MONTHLY | Standard | ₹299 / month | 3 a month | 15 | 600 a month | on |
| STANDARD_ANNUAL | Standard Annual | ₹1,999 / year | 3 a month | 15 | 600 a month | on |
| PRO_MONTHLY | Pro | $12 / month | 10 a month | 30 | 2500 a month | on |

We should also restrict everyone to atmost 20 messages a minute.. after all **this**

## Phase 0: data
- [x] `backend/payment_models.py`: tables `subscription_plans`, `plan_features`, `user_subscriptions`, `payments`, `webhook_events`, `usage_events`
- [x] `backend/billing/catalog.py` and `seed.py`: write the plans above into the database at startup, never overwriting edited rows
- [x] `backend/database.py`: register the tables and run the seed
- [x] `docs/subscriptions.sql`: rollback
- [x] `backend/tests/test_billing_models.py`

## Phase 1: take a test payment
- [x] `backend/billing/razorpay_api.py`: direct REST calls with `httpx`, signature checks
- [x] `backend/billing/failures.py`: clear failure messages
- [x] `backend/billing/service.py`: status, subscribe, verify, change plan, cancel, apply webhook
- [x] `backend/billing/routes.py`, mounted in `backend/main.py`
- [x] `backend/task_queue.py` and `backend/worker.py`: billing queue and retry sweep
- [x] `backend/scripts/sync_razorpay_plans.py` and the env examples
- [x] Tests: routes, webhook, failure messages
- [ ] Postgres test written, not run (needs `BILLING_PG_URL` set to an empty database)
- [ ] Manual test-mode run (needs Razorpay test keys and a tunnel)

Routes: `GET /api/billing/plans`, `GET /api/billing/status`, `POST /api/billing/subscribe`,
`POST /api/billing/verify`, `POST /api/billing/change-plan`, `POST /api/billing/change-plan/cancel`,
`POST /api/billing/cancel`, `POST /api/webhooks/razorpay`.

## Status on 2026-12-02
- Passing: `test_billing_models`, `test_billing_failures`, `test_billing_routes`, `test_billing_webhook`.
- Not run: `test_billing_pg` (no throwaway Postgres), `test_ownership` (no Redis server reachable).
- Nothing is committed yet.

Changes from the approved Phase 0-1 plan:
- A switch cancels the old plan only after approval, and status shows only approved switches.
- If the current plan fails while an approved switch exists, the switch is kept. Unapproved ones are dropped.
- Failure messages do not include the amount, date or plan name.
- Added `fetch_invoice`, to link `payment.failed` to a subscription.
- Duplicate webhooks are caught by the unique constraint (IntegrityError), not ON CONFLICT.

Known limits:
- After cancelling, the user cannot subscribe or change plan until the period ends.
- At a switch, the user may briefly show as free until the new plan's activation webhook arrives.
- The "plan not available yet" (409) case has no test.

## Test-mode run
1. Set `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET` and `BILLING_ENABLED=true`.
2. From `backend/`: `python -m scripts.sync_razorpay_plans`.
3. Start a tunnel and register `/api/webhooks/razorpay` for `subscription.*` and `payment.failed`.
4. Subscribe, switch plan, force a failed renewal, and resend a webhook.

## Phase 1 leftovers
- (Pending D14) Add the amount, date and plan name to failure messages ("Your ₹299 Standard renewal on 2 Jan failed: …").
- Test-mode run: confirm that `start_at` works for switching and that a failed charge links to its subscription.
- Run `test_billing_pg` against an empty Postgres and `test_ownership` with Redis up.

## Phase 2: enforce plan limits (backend)

**Built on 2026-12-05.** The decisions in this box replace anything below that disagrees.
- Free trial is the catalogue values: 5 trips and 100 messages lifetime, 3 days per trip, no place details.
- Only typed chat counts as a message. Voice turns and AI trip edits don't count yet.
- Limits are per message, however it reaches the server. One gate (`chat_message_gate`) applies 20 a minute and the plan limit.
- Place details: only `/api/places/details` is blocked (402 before any Google call). Nearby results and chat cards are unchanged.
- No carry-over: a new plan counts from zero. A switch starts at the period end.
- `LIMITS_ENABLED=false` by default: usage is recorded, nothing is blocked.
- Not built: voice limits, `phone_hash` and OTP (2b), frontend.
- `user_subscriptions.scheduled_start_at` now also records when a plan first became active.
- Trips are counted by trip id, so reusing a `clientRequestId` after a delete isn't free.

**Original design (partly replaced by the box above)**

**Goal:** every trip, trip length, chat message and place-details response is checked against the user's plan. Going over a limit returns one clear error the frontend can act on.

**Files**
- New `backend/billing/limits.py`, the only place limits are checked:
  - `class PlanLimitError(Exception)` with fields `feature`, `limit`, `used`, `resets_at` and `plan_code`
  - `def entitlements(db, user_id) -> PlanStatus`: reuses `get_status` (`backend/billing/service.py:116`)
  - `def check_cap(db, user_id, feature, value) -> None`: used for trip length
  - `def consume(db, user_id, feature, request_id, reference_type=None, reference_id=None) -> Usage`: counts usage and records it in one step
  - `def usage_summary(db, user_id) -> dict[str, Usage]`: used for status and the UI
  - `def allows(db, user_id, flag) -> bool`: checks a flag such as `place_details`
- `backend/payment_models.py`, `UsageEvent`:
  - Add `phone_hash` (nullable, indexed), to be used for the trial once OTP exists.
  - Keep `request_id` unique per user and feature, so a retried request isn't counted twice.
- `backend/trip_lifecycle.py`:
  - `create_trip_for_user` calls `check_cap("trip_max_days", total_days)` and then `consume("trips", request_id=clientRequestId or trip id)`, both after validation and in the same transaction as the insert.
  - **Changed on 2026-12-08 (T7 below):** submit now only calls `check_available(..., pending=<GENERATING trips>)`. The trip is counted with `record("trips", request_id=trip id)` in the commit that makes it READY (`backend/trip_lifecycle.py:106`).
  - The existing `clientRequestId` replay (`:300-309`) returns before any counting.
- `backend/main.py` `update_trip_endpoint` (`:2758`): `check_cap` when the dates change.
- `backend/tour_guide_service.py`: `consume("chat_messages")` at the start of `process_concierge_message` and `stream_concierge_events`. That covers all six chat entry points.
- Voice:
  - `backend/voice/pipeline.py:90` counts one message per user turn (see decision D2).
  - `backend/voice/ws.py` and `backend/livekit_voice/agent.py`: when the limit is hit, the user hears "You've used this month's messages" and the session ends.
- Place details, when the flag is off:
  - Strip `rating`, `user_rating_count`, `open_now` and `hours` on the server, in one helper `strip_place_details(place)` used by `/api/places/nearby`, `/api/places/details`, chat place cards (`backend/tour_guide_service.py:668`) and the rating text in `backend/guide_places.py`.
  - Responses carry `"details_locked": true` so the UI can show a lock instead of an empty field.
- `backend/main.py`:
  - One exception handler maps `PlanLimitError` to **402**, with body `{"detail": "<clear sentence>", "code": "PLAN_LIMIT", "feature", "limit", "used", "resets_at", "plan_code", "upgrade_to"}`.
  - `_ws_error_status` (`:1655`) maps it to 402 with the same payload.
- `backend/billing/service.py`: `PlanStatus` gains `usage` (from `usage_summary`), so `/api/billing/status` shows "2 of 3 trips used, resets 1 Jan".
- New switch `LIMITS_ENABLED`, default false, separate from `BILLING_ENABLED`, so limits can go live after billing has been tested.
- `docs/subscriptions.sql`: add the `phone_hash` column and its rollback line.

**Data flow**
A request goes to the existing route, then:
1. `limits.consume` → `get_status`, which picks the plan's feature.
2. Count `usage_events` for the window.
3. If the limit is reached, raise `PlanLimitError`, which becomes a 402.
4. Otherwise insert the usage row and continue.

Windows:
- MONTHLY: calendar month in Asia/Kolkata. `period_start` already exists for this (decision D3).
- LIFETIME: every row for the user.

To stop two parallel requests both getting the last slot, take `SELECT … FOR UPDATE` on the user's `auth_users` row (Postgres) before counting.

**Edge cases**
- **Demo account:** keeps its own limits in `backend/demo.py` and skips plan limits.
- **Plan ends mid-month:** the user drops to free-trial limits. Trips already created stay viewable and editable, but can't be lengthened past the new cap.
- **Upgrade mid-month:** usage carries over ("2 used of 10").
- **Downgrade at a switch:** if usage is over the new limit, nothing more is allowed until the reset.
- **Failure handling:**
  - If the trip insert fails after `consume`, the same transaction rolls back the usage row. (Since T7, nothing is recorded at submit, and a trip whose generation fails is deleted without being counted.)
  - If a chat stream fails after counting, the message stays counted (decision D4).
- **Existing users when this launches:** counting starts from zero for everyone, and existing trips don't count (decision D6).
- **`LIMITS_ENABLED=false`:** `consume` only records usage and never blocks, so real usage can be measured first.

**Tests**
- `backend/tests/test_billing_limits.py`, on SQLite with the fake Razorpay from `backend/tests/fake_billing_setup.py`:
  - The free trial allows 1 trip, and the second is 402 with the payload.
  - Standard allows 3 trips a month and resets next month (by faking `period_start`).
  - A trip of 16 days on Standard is 402, and 15 is allowed.
  - Editing dates past the cap is 402.
  - The 61st message is 402 on the HTTP, stream and WebSocket paths.
  - A replayed `clientRequestId` isn't counted twice.
  - The demo account is exempt.
  - Place responses have no rating or hours on the free trial, and do have them on Standard.
  - `LIMITS_ENABLED=false` never blocks.
  - `/status` shows usage.
- Postgres test: two parallel `consume` calls at the last slot give exactly one success.

**Order**
1. `limits.py` and its unit tests.
2. Trips.
3. Chat.
4. Voice.
5. Place details.
6. The 402 handler and WebSocket mapping.
7. Usage in status.
8. OTP and trial abuse, in a separate Phase 2b (below).

**Phase 2b: free trial by phone (OTP)**
- `POST /api/auth/otp/send` and `/verify`:
  - The phone number is stored as a hash on the user.
  - One free trial per phone hash.
  - Rate limits: 3 sends per number per hour and 10 per IP.
- An SMS provider is needed (decision D7).
- Until 2b ships, the free trial is one per account (decision D5).

## Phase 3: frontend

**Built on 2026-12-06.** This box replaces anything below that disagrees.
- One `/upgrade` page, after Trips in the sidebar and as a 6th bottom tab. No Profile section, Home banner or place-detail locks yet.
- Limit messages are inline (chat, concierge, trip wizard), never name a plan, and link to Upgrade.
- A cancelled plan that is still running can line up its next plan (its own included).
- Complimentary plans (`gateway=MANUAL`). Grant them from `backend/`: `python -m scripts.grant_complimentary --signed-up-before <date> [--until <date>] [--dry-run]`.
- An approved switch is marked by `current_period_start` on the SCHEDULED row.

**Original design (partly replaced by the box above)**
**Goal:** users can see plans, pay, see their usage, switch or cancel, and understand any failure or limit.

**Files**
- New `frontend/src/services/billingApi.ts`, using `fetchWithAuth`:
  - Calls: `getPlans()`, `getStatus()`, `subscribe(code)`, `changePlan(code)`, `cancelChange()`, `verify(payload)`, `cancel()`
  - `parsePlanLimit(res) -> PlanLimit | null` reads the 402 payload.
- New `frontend/src/services/razorpayCheckout.ts`:
  - Loads `https://checkout.razorpay.com/v1/checkout.js` once.
  - `openCheckout({key_id, subscription_id, name, prefill}) -> Promise<CheckoutResult>`, with `handler` resolving the call and `modal.ondismiss` rejecting it.
- New `frontend/src/store/reducers/billingSlice.ts`:
  - Holds plans, status and usage, built with `createCacheSlice` and registered in `frontend/src/store/reducers/index.ts`.
  - **Not persisted**, so `CACHE_VERSION` stays the same. It is cleared on sign-out through `resetAllCaches`. If we later persist it, bump `CACHE_VERSION`.
- New `frontend/src/components/billing/PricingPage.tsx` on route `/pricing`, in the `App.tsx:157-201` block:
  - Plan cards come from `/plans`, so names and prices are never hard-coded.
  - The current plan shows "Your plan". The other cards say "Subscribe", or "Switch on <date>" for a user who already has a plan.
  - Guests see "Create an account to subscribe".
- New `frontend/src/components/billing/PlanSection.tsx` inside `ProfilePage.tsx`, between the chips and the settings list:
  - Shows the plan name, renewal date or "ends on <date>", and usage bars ("2 of 3 trips · resets 1 Jan").
  - Buttons: "Change plan", "Cancel plan" and "Cancel switch".
- Change plan:
  - Opens a `BottomSheet` saying "Your new plan starts on <date>. You keep <plan> until then."
  - Then Checkout, then "Switching to <plan> on <date>".
- New `frontend/src/components/billing/RenewalFailedBanner.tsx`:
  - Shows `failure_message` exactly as the server sends it, with a "Subscribe again" button.
  - Appears on Home and in the Profile sheet.
- New `frontend/src/components/billing/UpgradeSheet.tsx`, opened from any 402. It says "You've used 3 of 3 trips this month. Resets 1 Jan, or upgrade to Pro."
  - Wired into the trip wizard catch (`TripCreationWizard.tsx:295`; `TripContext.createTrip` must keep `status` and the payload, also on the WebSocket path).
  - Wired into the tour guide (`TourGuidePage.tsx`; reuse or replace the modal at `:810-860` and drop "Cruiser Pro").
  - Wired into `AIAssistantDrawer.tsx:207`.
- Place details: where `details_locked` is set, show "Ratings and hours on paid plans" instead of the rating and hours, in `PlaceDetailsPage.tsx:210-226`, `GuidePlaceCards.tsx:42-72`, `PlaceDetailSheet.tsx`, `FoodSheet.tsx`, `ExplorePage.tsx` and `HomePage.tsx`.

**Data flow**
1. The user taps Subscribe → `subscribe(code)` → `openCheckout`.
2. On success → `verify` → refresh the status.
3. Because the webhook is the source of truth, poll `/status` every 2 s for up to 20 s while it still says PENDING.

**Edge cases**
- **Checkout closed:** nothing changes, and the user can tap again (the backend reuses the PENDING row).
- **Verify fails but the payment went through:** show "Payment received, activating…" and keep polling.
- **`BILLING_ENABLED=false` (503):** the pricing page shows the plans with "Coming soon".
- **Pro in USD:** show "$12 / month, cards only".
- **Session expires during checkout:** the existing 401 flow handles it.

**Tests** (plain Node `.mjs`, added to the `test` script in `frontend/package.json:10`)
- `frontend/tests/billingApi.test.mjs`: `parsePlanLimit` on 402, other statuses, and bad JSON.
- `frontend/tests/billingSlice.test.mjs`: the reducers, and the reset on sign-out.

**Verification:** `npm run build && npm run lint && npm test`, then a manual run in Razorpay test mode covering subscribe, switch, cancel, a failed card, and each limit.

**Note:** CLAUDE.md points to `docs/caching-spec.md`, which doesn't exist. Either restore it or remove the line.

## Phase 4: fewer database round trips

**Built on 2026-12-06.** Each number is statements per request, counted in the tests.
- Upgrade page: plans 5 → 1 (0 when kept in memory, 60 s); status 10 / 14 (paid / free) → 2 / 3, fewer once the user's rows are cached.
- Opening a trip: activities in one query instead of one per day (a 5-day trip went from 8 queries to 4; it no longer grows with days).
- Sign-in on a cache miss: 4 queries and a commit → 1 query (no commit unless something changed).
- Home (`/api/tour-guide/nearby`): no second preferences query.
- Chat and trip creation, limits off: counting is one insert (was 5 to 6). Limits on keeps the row lock. A chat reply and its question are saved in one transaction.
- User's subscription rows are cached in Redis for 5 minutes (`BILLING_STATUS_CACHE_SECONDS`), cleared by any commit that changes a subscription and on sign-in and sign-out; the end date is checked on read. A change made straight in SQL shows at the next sign-in or within 5 minutes.
- The free plan and the plan list are kept in memory (`BILLING_CATALOG_CACHE_SECONDS`, 60 s).
- Billing is saved in the browser and prefetched after sign-in (`CACHE_VERSION` is now 2, so saved trips, places and chat were reset once).
- Not done: merging the three trip-package WebSocket calls (needs a frontend change), a daily job for plans that end by date, voice turns not counted against the chat limit.

## Phase 5: reconcile and hardening
**Files**
- New `backend/billing/reconcile.py`, run by the worker once a night (with the same timer pattern as the 5-minute sweep):
  - For every PENDING, SCHEDULED, ACTIVE or CANCELLED row with a gateway id: `fetch_subscription`, then `sync_from_gateway`, logging any difference.
  - PENDING rows older than 24 h: cancel them on Razorpay and set them to EXPIRED (`end_reason=ABANDONED`).
  - Webhook events that failed all 5 retries are listed in a daily alert.
- Alerting: email the failed events and reconcile differences, using the existing mail setup (`PARTNER_EMAIL`, booking emails). See decision D10.
- Account deletion: if a delete-account path exists, cancel the Razorpay subscription right away before deleting. If none exists, note it for when one is added.
- Go-live checklist:
  - Razorpay KYC and live keys.
  - International payments, for Pro.
  - Run `sync_razorpay_plans` in live mode and register the live webhook.
  - Set `BILLING_ENABLED=true` first; set `LIMITS_ENABLED=true` after a week of measured usage.
  - A rollback plan.
- Key and secret rotation steps written down.
- Logging check: no secrets, card or UPI details in the logs (grep test).
- Later, only if needed: refunds through the API, GST invoices, coupons and offers, an admin view of subscribers.

**Tests:** `backend/tests/test_billing_reconcile.py` with the fake Razorpay:
- A missed activation is fixed.
- An old PENDING row is expired and cancelled.
- A row that matches Razorpay is left alone.

## What the Phase 2-4 plans rely on
- One entry point creates every trip: `create_trip_for_user` in `backend/trip_lifecycle.py:285`. Its docstring already says limits belong there, and the demo-account limit sits at `:316-320`. Trip length is computed in `_parse_dates` (`:142-158`) against `MAX_TRIP_DAYS = 30` (`:24`). Dates can also change through `update_trip_endpoint` (`backend/main.py:2758`).
- Chat runs through 3 HTTP routes (`main.py:2650`, `:2676`, `:3542`) and 3 WebSocket actions (`main.py:1222-1243`). All of them end in `backend/tour_guide_service.py:789` or `:1043`. Voice turns go through `backend/voice/pipeline.py:90`.
- The other AI calls are itinerary regenerate (`backend/trip_actions.py:135`), swap, optimize, replan and refine (`main.py:4032-4073`), plus the `GENERATE_ITINERARY` worker job.
- Ratings and opening hours come from `backend/services/google_maps_service.py`: `:521-532`, `:731-732` and `_map_full_detail` at `:758-774`. Chat place cards add them at `backend/tour_guide_service.py:668-670`.
- Guests can't create trips or chat today (401), so limits only apply to signed-in users.
- There is no OTP or SMS code anywhere.
- Errors are plain `HTTPException(detail=str)` with no error codes, and 402 isn't used anywhere.
- The frontend is Vite, React 19, Redux Toolkit and react-router 7. Profile is a bottom sheet (`frontend/src/components/profile/ProfilePage.tsx`) whose settings rows do nothing yet.
- API calls go through `fetchWithAuth` (`frontend/src/config/apiConfig.ts:121`).
- There's an upgrade modal (`frontend/src/components/tour-guide/TourGuidePage.tsx:810-860`), but it currently fires only for the 1,000-character limit and mentions "Cruiser Pro".
- Cache slices are built with `createCacheSlice`. `CACHE_VERSION` is at `frontend/src/store/cache/persist.ts:4`.
- `docs/caching-spec.md` (named in CLAUDE.md) doesn't exist.
- Frontend tests are plain Node `.mjs` files, and none of them covers the store.

## Decisions to make
None of these is decided yet. The phase plans above assume the recommendation, so revisit the matching part if you choose differently. Write your choice in the last column.

| # | Question | Recommendation | Your decision |
|---|---|---|---|
| D1 | Do AI trip edits (regenerate, swap, optimize, replan, refine) use up messages? | Count regenerate as 1 message; don't count the rest, which keep their current rate limits. | |
| D2 | Does a voice turn count as a chat message? | Yes, 1 per spoken turn. | |
| D3 | Do monthly limits reset on the calendar month (IST) or on the subscription date? | Calendar month: simpler, and the same for annual plans. | |
| D4 | Is a message counted if the AI reply fails? | Count it before the call. Refund it only if the failure was ours (a 5xx before any text was sent). | |
| D5 | Before OTP exists, who gets the free trial? | Every signed-up account, one trip lifetime. Accept some abuse until 2b. | |
| D6 | Do existing users' trips count when limits launch? | No. Everyone starts at zero. | |
| D7 | Which SMS provider for OTP? | MSG91 (India, DLT templates), or Firebase Phone Auth if you'd rather not register DLT. | |
| D8 | When a trip limit is hit, can users delete a trip to free a slot? | No. A trip counts when it's created. **Changed by T7 (2026-12-08): a trip counts when it becomes READY.** Deleting a READY trip still doesn't free a slot. | |
| D9 | Are place details hidden on the server or only in the UI? | Server: free users never receive the data. | |
| D10 | Who receives billing alerts, and how? | Email to one admin address (new `BILLING_ALERT_EMAIL`). | |
| D11 | Is Pro (USD) shown to everyone, or only outside India? | Everyone, marked "cards only". | |
| D12 | Is international payments enabled on Razorpay? | Needed for Pro. Check the dashboard. | |
| D13 | If a user cancels an approved switch, can their current plan still end at period end? | Yes, with the date shown clearly. | |
| D14 | Should failure messages include the amount, date and plan? | Yes (Phase 1 leftover). | |

---

# Trip AI: open places first (jishnu/budget)

Started 2026-12-08. Goal: never show a place that is closed at its time, and give the AI the opening hours before it plans, not after.
This section is the record in the repo. The full approved plan was kept locally, outside the repo.

## Decisions
| # | Decision |
|---|---|
| T1 | Opening hours are an input to planning, not a fix applied afterwards. No re-timing or moving pass. |
| T2 | At submit, each place's weekly hours are precomputed as `(start, end)[]` for the 7 weekdays. The prompt maps them onto the trip's dates, so the AI picks each place and its time knowing when it's open. |
| T3 | The cache lasts 5 days and is updated incrementally. Each place has its own Redis entry, and each search query has its own list of place ids. A query re-runs on Google only when its list is missing or more than 5 days old. Any lookup that returns a place refreshes that place's entry. The cache is never wiped and fetched whole. |
| T4 | A closed place is never shown. Generation, Budget AI, the swap modal and the concierge pick only from places that are open at that day and time. The swap endpoints also refuse closed places on the server. |
| T5 | Places with no opening hours on Google are excluded, because they are unreliable (for example, unlisted ghats). |
| T6 | Postgres stores only a status per activity (`hours_status`). Google's hours stay in Redis. |
| T7 | Failures get no refund and leave nothing stale. At submit, the plan limit is only checked, with trips still being made counted as pending. The trip is counted when it becomes READY. A new trip whose generation fails is deleted, and the user sees an error. If Google or the AI is unreachable at submit, nothing is saved or counted. A failed regenerate keeps the old itinerary. **This replaces subscription decision D8 above ("a trip counts when it's created").** |
| T8 | Part 2 gives the LLM one tool, `get_places_with_hours`, which returns places with `(start, end)` pairs. The decision step, a Tourist Trip Design Problem (TTDP) solver, is tuned in Part 2. In Part 1, code calls that function directly. |

## Part 1 steps
1. Google layer: `text_search_places(with_hours=...)` and `get_place_hours`.
2. `backend/open_places.py`: weekly pairs, the incremental cache, `open_at`, `require_open_at_slot`.
3. Billing: `limits.check_available` at submit and `limits.record` at READY. `demo` counts on READY.
4. Submit: check the limit, then prefetch places. A 503 means nothing was stored.
5. Generation: the prompt place block and rule 12, the hours check with one correction, `enforce_open`, saving `place_id` and `hours_status`. On failure, delete the new trip; on a failed regenerate, keep the old plan.
6. Budget AI: pick only from pool places open at the slot.
7. Swaps: the server builds the open candidates, and execute is refused with 409 when the place is closed.
8. Frontend: offline and 503 on create, the deleted-FAILED event, the swap modal, the drawer's time-slot fix, `CACHE_VERSION` 3.

## Part 2 (next)
Design only for now. It gets a detailed plan like Part 1 before any code.

**What Part 1 already gives it:**
- `get_places_with_hours` in `backend/open_places.py`, the incremental 5-day cache, and the weekly `(start, end)` pairs.
- `open_at` / `is_open` for "open at this date and slot".
- `chat_tools` in `backend/openai_client.py:338`, which runs the LLM tool calls.
- `backend/services/routes_service.py` for travel times.

**Plan:**
- `get_places_with_hours(query, near?)` becomes the only LLM tool, run through `chat_tools`. It returns `[{ref, name, type, rating, open: [[start, end], ...]}]` from the same cache, so the model can ask for categories beyond the fixed queries. Today the code calls it with fixed queries, and the model only sees the resulting list in its prompt.
- A TTDP / orienteering-with-time-windows solver turns the AI's choices into a schedule. It respects opening hours, travel time (`routes_service`) and the budget, and Budget AI reuses it.
- Still to decide:
  - whether the solver validates the AI's plan or builds the plan itself
  - how places are scored
  - the travel-time source
  - the tool-call cap
  - the Groq fallback
  - holiday closures: today only `regularOpeningHours` (the weekly pattern) is used. `currentOpeningHours` is fetched only for `openNow` in map search, and could cover trips starting within 7 days.

## Status
- [x] Part 1 done (2026-12-08). Committed in PR #46 (the "realistic budgets … trip AI picks only open places" commit). Before it runs on Postgres, apply `docs/hours_status.sql`.
  - Deviations from the plan:
    - The concierge swap reuses the server-built `open_swap_options` list. It does not carry `placeRef` through `ai_provider.generate_swap_recommendations`.
    - The Budget AI hours tests are in `backend/tests/test_budget_rebalance_hours.py`, because `test_budget_rebalance.py` already crashes at its ₹1,000 case (`budget_guard`).
    - `require_open_at_slot` takes the date and slot explicitly; `guard_swap` wraps it for the swap paths.
    - The concierge swap now checks that the activity is the user's (`find_owned_activity`). Before, it didn't.
  - Fixed in the same commit: `frontend/tests/budgetStrip.test.mjs` (its `check` helper called itself), so `npm test` runs all the way through again.
  - Known backend failures. They come from the `budget_guard` work in the same commit, not from Part 1. Test fixtures to update:
    - `test_step0`: 6 Budget AI failures (₹5,000 is below the `budget_guard` minimum).
    - `test_budget_rebalance`: crashes at `propose_changes(..., 1000)`.
- [ ] Part 2: the `get_places_with_hours` tool plus the TTDP decision step
