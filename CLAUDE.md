# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

VoyageAI (also called "Cruiser" in Docker/infra names): an AI travel companion. Layout: `frontend/` is the React/Vite app, `backend/` is a FastAPI service (flat modules, plus `backend/routers/`, `backend/voice/`, `backend/livekit_voice/`, `backend/billing/`, `backend/services/`, `backend/tests/`, `backend/scripts/`), `docs/` holds specs and deployment notes. `CLAUDE.md`, `README.md` and `docker-compose.yml` stay at the root.

## Commands

Frontend (run from `frontend/`):
```sh
npm run dev       # Vite dev server on :5173
npm run build     # tsc -b && vite build. This is the only type check, there is no separate typecheck script
npm run lint      # oxlint (config: .oxlintrc.json)
```
The frontend has no test runner. `npm test` runs plain-node tests in `frontend/tests/` (`activeTrip`, `mapLogic`, `voiceEngine`, `liveKitFallback`, `textVoice`, …); `tests/tsload.mjs` transpiles a `.ts` file and its relative imports with TypeScript.

Backend (run from `backend/`, needs Postgres + Redis reachable):
```sh
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 80       # API + /docs (test mode runs on port 80)
python worker.py                                       # Redis queue worker (at the moment every itinerary job fails with no_planner, see "No itinerary planner")
python -m tests.test_rate_limiter                      # standalone async script (not pytest); hits a live Redis
python -m tests.test_step0                             # Step 0 checks: SQLite + local Redis, no real AI
python -m tests.test_no_planner                        # creation refused with 410 no_planner, no Google call, nothing saved
python -m tests.test_trip_create_open_places           # the open_places pool fetch end to end (Google faked, planner switched on)
python -m tests.test_ownership                         # another user's trip refused everywhere
python -m tests.test_step0e                            # past trips closed, itinerary/add ownership
python -m tests.test_voice_text                        # typed voice turns: login, limits, daily ceiling, Confirm card
python -m tests.test_voice_step1                       # speech-to-text step; the debug-store part needs VOICE_TEST_PG_ADMIN_URL
python -m tests.test_voice_step1b                      # spoken reply (Sarvam simulated); no audio:text:* keys written
python -m tests.test_place_details                     # /api/places/details (Google simulated)
python -m tests.test_map_stage1                        # place search ranking, quota/paused, Geocoding v4 (Google simulated)
python -m tests.test_map_stage3                        # /api/routes/compute + voice get_travel_time (Google simulated)
python -m tests.test_map_stage4                        # key names, routes cache off, attribution notes, check_keys
python -m scripts.check_keys [--strict]               # Google key names/safety; no network, never prints a key
python -m tests.test_voice_step5                       # voice actions: trip_actions, Undo, confirm-once, never delete
python -m tests.test_trip_area                         # add-to-itinerary: place_outside_trip_area guard
python -m tests.test_voice_errorlog                    # agent error_code/detail, logs/voice_errors.md, debug-store columns
python -m tests.test_voice_one_statement [--real]      # LiveKit ownership+context in one statement (local PG; --real: read-only compare)
python -m scripts.calibrate_cost_guard                 # refit the local semantic cost-guard thresholds
python -m scripts.eval_cost_guard [--label X]          # REAL API: 120-line labelled set (tests/fixtures/cost_guard_eval.json) through the production guard; gates, exit 1 on fail
```
Tests are plain scripts (not pytest) in `backend/tests/`; one-off scripts are in `backend/scripts/`. Both add `backend/` to `sys.path`, so they also run as `python tests/<name>.py`. The test scripts delete every `rl:*` key in the local Redis.

Docker: `docker-compose up` starts postgres (5432), the backend (host 5247 → 8000) and the frontend served by nginx (5248). Compose does not start Redis or the worker. Compose builds the frontend from `./frontend` (`frontend/Dockerfile` + `frontend/nginx.conf`) and the backend from `./backend`; it reads `${VITE_API_BASE_URL}` and `POSTGRES_*` from a root `.env` (see the root `.env.example`). The frontend is also deployed to Netlify (`frontend/netlify.toml`, base `frontend`; the Netlify UI's Base directory must be `frontend`; SPA catch-all redirect).

## Backend URL (currently an ngrok tunnel to http://localhost:80)

The frontend dev server runs on :5173 and calls the ngrok URL in `frontend/.env` (this tunnel since 28 Nov 2026; it changes when ngrok restarts). Path: ngrok → nginx on :80 (`D:\nginx-1.30.4\conf\nginx.conf`, round-robin) → uvicorn on :8000 and :8001, so `TRUSTED_PROXY_HOPS=2`. `apiConfig.ts` sends `ngrok-skip-browser-warning` for ngrok hosts only. To go back, use `http://localhost:80` / `ws://localhost:80` and `TRUSTED_PROXY_HOPS=1`. When the user asks to change the backend URL, update **all** of these together:
1. `frontend/.env`: `VITE_API_URL`, `VITE_API_BASE_URL`, `VITE_WS_URL` (ws:// or wss://).
2. `frontend/src/config/apiConfig.ts`: `DEFAULT_BACKEND_URL`.
3. `frontend/vite.config.ts`: the `/api` and `/ws` proxy targets.
4. If the *frontend* moves to a new origin: add it to `ALLOWED_ORIGINS` in `backend/.env` (or `_DEFAULT_ALLOWED_ORIGINS` in `main.py`).
5. If a proxy or tunnel is put in front of the API: set `TRUSTED_PROXY_HOPS` in `backend/.env`.
6. The uvicorn `--port` in the commands above, and this section.
Restart `npm run dev` after editing `frontend/.env`; Vite reads it only at startup.

## Backend architecture

- **Two parallel APIs.** The frontend's main transport is one long-lived WebSocket (`/ws/app`, `frontend/src/services/wsClient.ts`). It sends RPC frames `{id, action, payload}`, and `process_ws_action` in `routers/ws_app.py` dispatches them by action name (`trips:create`, `trips:get_itinerary`, `tour_guide:chat`, `auth:login`, …). The connection loop (`websocket_tour_app_endpoint`) resolves the user from each frame's token once (`resolve_ws_session`), applies a per-action Redis rate limit (`WS_RATE_LIMITS`), and passes `session` into `process_ws_action`. Actions not in `WS_PUBLIC_ACTIONS` require login, and every action in `WS_TRIP_ACTIONS` has its `trip_id` ownership-checked and normalized before the branch runs. When adding a WS action, add it to these sets rather than doing auth inside the branch. REST (`/api/*`) is used for register/login/session, saved places, and as a fallback when a WS call fails. Most features are implemented separately in both paths, so a behaviour change usually has to be made in both.
- **`main.py` only assembles the app**: middleware, CORS, lifespan, `include_router`. No handlers.
  - Handlers are in `backend/routers/`, one module per domain. Each exposes `build_<name>_router(get_current_user)`, the same shape as `billing/routes.py` and `livekit_voice/token_route.py`. `trip_days.py` holds the itinerary routes, `trip_export.py` the printable page, `budget.py` a trip's budget, rebalance and expenses, `ws_app.py` the sockets.
  - What two or more routers share (`get_current_user`, rate limiters, cookie/token helpers, metrics, `verify_trip_ownership`) is in `deps.py`. Exception handlers are in `error_handlers.py`.
  - The mount order in `main.py` matters: `places` and `trip_days` have fixed paths (`/api/trips/highlights`, `/api/trips/itinerary/…`) that must come before `/api/trips/{trip_id}/…`.
  - Many routes are registered under several aliases at once (for example `/trips` and `/api/trips`, or `/api/chat` and `/api/tour-guide/chat`). Keep the stacked decorators together when you edit a handler. The `*_service.py` modules hold the logic, and some are imported lazily inside handlers.
  - Tests patch a name in the module that uses it (`ws_app.check_ws_rate_limit`, `deps.general_limiter`), not on `main`.
- **DB**: `database.py` has one pooled SQLAlchemy engine tuned for Neon serverless Postgres (pre_ping, recycle=300). Use `get_db` for routes and `get_db_context` elsewhere. Tables are created by `init_db()` at import time in `main.py`, using `Base.metadata.create_all`. There is no Alembic, so schema changes to existing tables need manual SQL. ORM models are split across `models*.py` and `payment_models.py`. They must be imported before `init_db()` so they register.
- **No itinerary planner at the moment.** The LLM itinerary generator was removed and the new planner is not built yet.
  - `trip_lifecycle.PLANNER_AVAILABLE` is `False`, so `create_trip_for_user` refuses with `TripPlannerUnavailable` (410, header `X-Trip-Failure: no_planner`) over REST and WS. It refuses before validation, any Google call or any save; only a repeated `clientRequestId` still returns its existing trip.
  - The queue is still wired: `task_queue.enqueue_itinerary_generation` → `worker.py` → `itinerary_service.process_async_itinerary_generation` → `publish_trip_event` → `events_listener` → `connection_registry.push_to_user` → `ITINERARY_READY` to the trip owner's `/ws/app` sockets. Every job fails with `no_planner`: a new trip is deleted and leaves a one-hour failure marker (`raise_if_trip_failed` in `deps.py` answers 410), and a trip that already has an itinerary (regenerate) keeps it and goes back to `READY`.
  - Existing trips still work: read, swap, optimize a day, weather replan, refine, rebalance, export.
  - Tests that create trips set `trip_lifecycle.PLANNER_AVAILABLE = True` in their setup.
- **`open_places.py` is the opening-hours pool**: real Google places near a destination with their weekly hours, cached 5 days. Swaps and the budget rebalance pick only from it. `create_trip_for_user` also fetches it, but that line is not reached while creation is refused; `tests/test_trip_create_open_places.py` keeps it working.
- **Trip creation** lives in `trip_lifecycle.create_trip_for_user`. It refuses at the moment (see above). The code after the refusal handles:
  - validation, with a 30-day and 20-traveler limit
  - idempotency via `clientRequestId`
  - `adultsCount`/`childrenCount`
  - `budgetAmount`, saved as `budget.targetAmount`. `budget.level` is derived from it by `budget_level_for` (per person per day; a child counts as half).
  - an optional `origin` starting city, stored once in the `cities` table (`models_place.get_or_create_city`) and linked by `trips.origin_city_id`
  - queueing the itinerary job

  Both REST and WS call it, and so will the voice agent. Don't re-implement it in a handler. `serialize_trip(trip, db)` is the shared response shape.
- **Trip actions** (`trip_actions.py`): add expense, swap activity, mark done, regenerate itinerary, save/unsave place. The `/ws/app` handlers, the saved-places REST routes and the voice tools all call these; each checks ownership itself. Change the rule there, not in a handler. `places:save` / `places:unsave` are WS actions too (the voice Undo uses them).
- **Past trips close themselves on read:** `trip_lifecycle.close_finished_trips(db, trips)` sets open trips whose `end_date` is before today to `COMPLETED`. "Today" is `today_ist()`, the India date. It's called from `trips:list`, `GET /api/trips` and `GET /api/trips/{id}`, so there is no scheduled job. Call it from any new endpoint that lists or returns trips.
- **Suggested transport** (`trip_transports` rows with status `RECOMMENDED`) was written by the removed generator. Older trips still have such rows; nothing creates new ones.
- **Schema additions without migrations:** new columns on existing tables must also be added as `ALTER TABLE … ADD COLUMN IF NOT EXISTS` in `database.init_db()`. `create_all` won't add them. Examples: `trips.origin_city_id`, `itinerary_activities.is_done`.
- **Weather** comes from `weather_service.get_trip_forecast` (Open-Meteo, no key, up to 16 days ahead). It raises `ForecastUnavailable` instead of inventing weather.
- **Ownership**: all "does this user own this trip/activity" checks go through `ownership.py` (`find_owned_trip`, `require_owned_trip`, `find_owned_activity`, …). They never fall back to another user's data. `verify_trip_ownership` in `deps.py` wraps `require_owned_trip`; use the returned trip's `id` afterwards, since the frontend sends IDs with or without the `trip_` prefix.
- **`request.state.user`** only ever holds a full `AuthUser` (set by `get_current_user`). `UserRateLimiter` stores its key in `request.state.rate_limit_user_id` instead.
- **Redis has two clients**: a sync one in `redis_client.py` (queue/pubsub/cache, `REDIS_HOST`/`REDIS_PORT`) and an async one inside `rate_limiter.py` (`REDIS_URL`).
- **AI**: `ai_provider.py` defines `MockAIProvider`, `GeminiProvider` and `OpenAIProvider` (same prompts as Gemini; the call goes through `openai_client.py`). None of them can generate an itinerary.
  - `AI_PROVIDER` (default `openai`) chooses the provider per call: `openai` means OpenAI first, then Gemini; `gemini` and `mock` mean only that provider.
  - Call sites with their own prompt use `ai_provider.complete_json(prompt)`. Never call Gemini or OpenAI HTTP directly elsewhere.
  - `OPENAI_API_KEY` and `OPENAI_MODEL` are in `backend/.env`. The `GROQ_*` settings are left over: no call goes to Groq.
  - The cost guard follows the same order (`COST_GUARD_BACKEND=openai`: `OpenAIClassifier`, then `GeminiClassifier`) and still fails closed. Provider errors are raised, never replaced with mock data: mock output looks real to users and must only appear with `AI_PROVIDER=mock`. Add new AI capabilities to the interface and to both implementations. The tour-guide chat is in `tour_guide_service.py`, not in `ai_provider.py`.
- **Cost guard** (`cost_guard.py`): a fail-closed intent classifier (`travel/emergency/off_topic/unknown`) runs before any paid concierge answer. Keep the `(allowed, gate, reply)` return contract and the `PASSED_ESSENTIAL_NEED` emergency path. Never make it fail open. It guards `tour_guide:chat`/`/api/chat` and the free-chat path of `/api/ai/concierge`.
- **Rate limiting** (`rate_limiter.py`): Redis ZSET sliding window. `NetworkRateLimiter` keys on the client IP, normalized to /64 for IPv6. The IP comes from `client_ip_from`, which ignores `X-Forwarded-For` unless `TRUSTED_PROXY_HOPS` > 0 (default 0, because the API is reached directly). Behind a proxy, set it to the number of proxies, and only the entry that proxy appended is trusted. Login, register and paid-AI limiters use `fail_closed=True` (503 when Redis is down); the rest fail open. Tokens are never read from URL query strings on HTTP routes. `UserRateLimiter` keys on the session user and uses a cache-aside session lookup (`session_cache:{token}`), which is warmed on login and invalidated on logout. Routes attach the named limiter instances (`general_limiter`, `ai_limiter`, `ai_chat_limiter`, `places_limiter`, …) via `dependencies=[Depends(...)]`.
- Google Maps calls live in `services/google_maps_service.py`; the tour guide in top-level `tour_guide_service.py`.
- **Place search (map stage 1, 1b in stage 4):** named lookups use `places.search_places_detailed` = ONE Places Text Search (New) call; typing uses `places:suggest` (autocomplete only, 3+ chars) and a picked suggestion `places:resolve` (one Place Details). Keys: `GOOGLE_MAPS_SERVER_KEY` (`services/maps_keys.py`, old names read for one release); `python -m scripts.check_keys` checks names and tracked files. Attribution: `components/common/GoogleMapsAttribution.tsx` wherever Google content shows outside the map. The search function used by `/ws/app` `places:search`, `/api/places/search` and voice look-ups. Google only, never another provider. Landmark-first ranking from autocomplete `types`; ambiguous → voice asks up to 3 choices. Quota/paused → `MapSearchUnavailable` → HTTP/WS 503 "Map search isn't available right now", voice "Map search abhi available nahi hai", and `gmaps:paused:{api}` skips that API until midnight Pacific (60 s for per-minute limits). Reverse geocoding is Geocoding **v4** (v3 is refused on the demo key). **The demo key allows only 100 Place Details a day** — evals and live checks burn it; use mocked tests. `test_place_details` reads the real Redis cache: a second run within 24 h fails unless its `places:detail:*ChIJ*Test*` keys are deleted.

## Auth model

`auth.py` handles sessions. The server issues a random token and stores only `SHA-256(token)` in `sessions.token_hash`. The client carries the token in the `voyageai_session` HttpOnly cookie (7 days, SameSite=Lax), with `Authorization: Bearer` / `X-Auth-Token` as a fallback. `cookie_flags()` in `deps.py` sets Secure + SameSite=None over HTTPS and SameSite=Lax without Secure over plain HTTP (localhost). User identity must always come from the session, never from a `user_id` query or body param. Accounts are created only by `/api/auth/register`; `auth.authenticate_user` always requires the password and never creates users. CORS allows only `_DEFAULT_ALLOWED_ORIGINS` in `main.py` plus the comma-separated `ALLOWED_ORIGINS` env var (add a new frontend URL there). The global exception handler adds CORS headers only for those origins and does not return exception text.

## Frontend architecture

- `frontend/src/config/apiConfig.ts` resolves the backend URL: `VITE_API_URL`/`VITE_API_BASE_URL` (and `VITE_WS_URL` for WebSockets) from `frontend/.env`, else `DEFAULT_BACKEND_URL`. Send requests with `getDefaultFetchOptions()` (credentials: 'include' + auth headers). `getWsBaseUrl()` derives WebSocket URLs.
- **Trip wizard** (`features/trip/screens/TripCreationWizard.tsx`): Where (with optional starting city) → When → Who (adults/children) → Style → Budget amount → Review.
  - Review is step 6, where every field is editable on one page with a Proceed button.
  - `navigate('/trips/new', { state: { prefill: TripDraft } })` opens it pre-filled at Review. This is the voice "jump" target.
  - India-only place search is `features/trip/components/PlaceSearchField.tsx`.
- **"Add to itinerary" only for places in the open trip's area:** every screen uses `useCanAddToTrip()` (`features/trip/useCanAddToTrip.ts`, pure rule `tripArea.ts`): trip open + place within `TRIP_AREA_RADIUS_KM` (60, env `VITE_TRIP_AREA_RADIUS_KM`) of the destination (else of the itinerary activities' average). Otherwise only Save (`components/places/useSavedPlaceToggle.ts` on Home highlights and map cards) plus a muted "Outside your X trip area"; already-added places keep "Added to Day N". `/api/trips/itinerary/add` refuses farther places with 422 `error_code: place_outside_trip_area` (`backend/trip_area.py`, env `TRIP_AREA_RADIUS_KM`; any new way to add a place, e.g. a voice tool, must call `require_place_in_trip_area`), and a missing/`active_trip` ID with 404 "No trip is open"; it never falls back to the latest trip. Tour-guide cards (judged against the guide's picked trip) and highlight events follow it too: the AI gives their coordinates (null when unsure -> no Add). Every swap/edit/AI replacement (REST, WS, voice replan) calls `require_replacement_in_trip_area`; the swap sheet hides alternatives known to be outside.
- **Small actions with Undo:** `useToast().showToast({ message, undo })` from `components/common/UndoToast.tsx`. `ToastProvider` is mounted in `App.tsx`. Used for mark done (`TripContext.setActivityDone` → WS `trips:set_activity_done`), save/unsave place, and Explore/Food filters.
- **Which trip opens by itself:** `tripRepository.selectCurrentTripId()`. Order: the last-viewed trip if still current, then an ongoing trip, then the nearest upcoming one, otherwise none. It never picks a past trip; `isPastTrip()` means COMPLETED, or an end date before `todayInIndia()`. With no current trip, `/trip` (`ItineraryView`) shows an empty state with Plan a trip and Past trips. Past trips open only from the Past trips tab in My trips. Don't add other "fall back to the first trip" logic.
- **Map search** (`components/map/MapView.tsx`): a debounced `places:search`, India-only via `isInIndia()` from `PlaceSearchField.tsx`. It shows a pin and the straight-line distance from the GPS location only. The map always renders, starting over India when there is no location.
- **The map is Google Maps JavaScript only (map stage 2):** loaded once by `components/map/googleMapsLoader.ts` (`@googlemaps/js-api-loader`, key `VITE_GOOGLE_MAPS_BROWSER_KEY` (old name still read for one release), `DEMO_MAP_ID`). Vector map, advanced-marker HTML pins (`mapPins.ts`, styles in `mapView.css`), `@googlemaps/markerclusterer`, map type switch, 3D tilt (vector only; weak GPUs get raster and the 3D button hides). `colorScheme` can only be set when a map is created, so a theme switch re-creates the map keeping the view. Markers are created once and updated in place. Pure logic in `mapLogic.ts` (unit-tested). No key / refused / paused → "Map isn't available right now", search and list still work; never another provider. Leaflet and the `mt1.google.com` tiles are gone. Dev-only probe page `/dev/map-lab` (not in production builds); `window.__vgMap` is set in dev only. `VITE_MAP_3D=true` adds a 3D fly-over on the trip page (lazy chunk). The Google packages go in the `vendor-maps` chunk (`vite.config.ts`), loaded only by the map page.
- **Routes (map stage 3):** `services/routes_service.py` + `POST /api/routes/compute` (login, `routes_limiter` 20/min). One `computeRoutes` call (no wildcard mask, `TRAFFIC_UNAWARE` except WALK, `languageCode en-IN`), cached only if `ROUTES_CACHE_TTL_S` > 0 (default 0 since stage 4: Google's terms 19.3 allow caching only lat/lng from Routes), pause key `gmaps:paused:routes`, per-user daily count `routes:calls:{user}:{date}`. Route Matrix is refused on the demo key. **Origin = the device's current location, always** (fix-origin-current): never a previous activity, hotel, trip destination, map centre or default. One source: `services/useDeviceLocation.ts` (store `services/deviceLocation.ts`, rules `services/deviceLocationLogic.ts`): reads on screen open (if older than 1 min) and on "Use my location again", no background polling; accuracy worse than 1 km = no Google call; the route origin moves only after a 300 m move; results kept in memory for the current origin only; under 150 m "Aap yahin hain", over 300 km "Aap is jagah se door hain" (no call); quota → straight-line labelled "straight-line". Map sheet: "From: Your location (accuracy N m)" + Route button + Car/Bike/Walk chips. Itinerary: every activity card with coordinates gets a line from your location (`TravelFromHere` in `components/itinerary/TravelLeg.tsx`; lazy, queued one at a time, Google for the first 8 per day, straight-line after). Tapping a line opens `components/common/RouteOriginSheet.tsx` (Open in Google Maps link, no API call). Voice: `get_travel_time` uses only the `location` ({lat, lng, accuracy_m}, ≤1 km) sent with `start`; without it: "Aapki location nahi mili, location on kijiye", no Google call. Tests also: `npm test` (`tests/deviceLocation.test.mjs`). Tests: `python -m tests.test_map_stage3`.
- **Browser checks of the map** need a real GPU: headless Chrome falls back to a raster map (no tilt). Use headed Chrome (`channel="chrome"`, `headless=False`).
- **`ITINERARY_READY`** (only `FAILED` with `no_planner` at the moment) for any of the user's trips sets `TripContext.readyNotice`. `components/trip/ItineraryReadyNotice.tsx` then offers to open the itinerary or download page.
- Data access is mostly WS-first with a REST fallback (see `features/trip/TripContext.tsx`). When both fail, throw an error for the UI to show; don't fabricate local stand-in records or sessions.
- The auth token is kept **in memory only** (`setAuthToken`). `main.tsx` clears localStorage and sessionStorage on every load, keeping only `cruiser_theme`. Do not add browser-storage persistence, since it is wiped on boot. Persist state server-side instead.
- State is split between React contexts (`AuthContext`, `AppContext`, `TripContext` in `features/trip/`, `NavigationContext`, `ThemeContext`) and a Redux Toolkit store (`frontend/src/store/reducers/`: `tourGuide`, `nearby`, `mapPlaces`, `trips` slices).
- Routing (`App.tsx`, react-router v7) is a mobile-first shell: bottom nav with Home `/`, Trip `/trip/*`, Explore and More, plus global sheets and modals. `AuthGuard` sends logged-out users to `/login` and users who haven't finished onboarding to `/onboarding`. `MapView` (Google Maps) is lazy-loaded.
- Styling: Tailwind v4 via `@tailwindcss/vite`, with many hard-coded hex colors (for example `#355F58`, `#1F2522`).

## Working on this repo: lessons learned

Mistakes made in earlier sessions, and what to do instead:

- **Check how the frontend calls a feature before describing or changing its flow.** An early architecture write-up assumed REST was the main path (`POST /api/trips`, `/api/chat`). In fact the app sends almost everything over the `/ws/app` WebSocket first. Grep `wsClient.sendRequest(` and `fetch(` in `frontend/src/` first. Then fix both the WS branch and the REST route, or neither.
- **Don't trust names or comments.** `verify_trip_ownership` didn't verify ownership. `from fastapi import requests` looked like the HTTP library but wasn't, so `/api/trips/itinerary/swap-options` always returned mock data. A function was also defined twice in the old single-file `main.py`, and the later copy silently won. After editing a router, check for duplicates: `grep -hoE "^ *(class|def|async def) [A-Za-z_]+" backend/routers/<file>.py | sort | uniq -d`.
- **No invented data, ever** (removed 13 Nov 2026): no mock lists (`mockData.ts` is gone), no default ratings, prices, hours, distances, descriptions, traveller counts or cities, and no MOCK payloads from the backend.
  - An unknown value shows "—" or is hidden. "Free" appears only when the cost is known to be 0.
  - When live data fails, the backend returns 503 and the screen says it couldn't load.
  - The app doesn't book cabs. `CabBookingModal` and `RidesPage` hand off to Uber (universal link) or Google Maps directions via `frontend/src/utils/rideLinks.ts`, and never write a transport or expense.
  - `places:nearby` needs coordinates and returns `[]` without them.
- **Silent fallbacks hide bugs.** The code used to swallow errors and return fake data: mock itineraries, `usr_local` sessions, local-only trips. Before assuming a feature works, check whether it is quietly returning a fallback.
- **Fallback queries can leak data.** `/api/trips/itinerary/add` accepted guests and fell back to "the latest trip overall", which meant another user's trip. Find these with `grep -n "db.query(TripModel)" backend/deps.py backend/routers/*.py | grep -v user_id`. Every hit must be inside an owner-checked path (`WS_TRIP_ACTIONS`, `verify_trip_ownership`, `require_owned_trip`).
- **Testing frontend logic without a test runner:** esbuild isn't installed (Vite here doesn't ship it). Transpile one `.ts` file with `require('typescript').transpileModule` and import the output from a scratchpad `.mjs`. This only works for files with type-only imports, such as `tripRepository.ts`.
- **Live end-to-end checks** against the user's running server are fine when needed. Use throwaway `step0check-*@example.com` accounts and delete them afterwards: remove rows with that `user_id` from every table, then from `auth_users`. Stop any worker you started.
- **Unused-file detection has false positives.** Files imported as `./App.tsx`, or by directory (`./store`, `../types`), look unused to a basename grep. Confirm before deleting, then rerun the check, because deleting one file can orphan another (for example `PackageInclusions.tsx`).
- **Never import `main.py` against the real database.** `database.py` calls `load_dotenv(override=True)`, and importing `main` runs `init_db()`. To test the backend locally, use the pattern in the next bullet.
- **Backend smoke-test pattern** (no real DB):
  - Replace `dotenv.load_dotenv` with a no-op.
  - Set a fake `DATABASE_URL` and `AI_PROVIDER=mock`.
  - Replace `database.engine` and `database.SessionLocal` with SQLite *before* `import main`, then `create_all`.
  - Use `TestClient` **as a context manager** (`with TestClient(app) as c:`). Without it, each request gets a new event loop and the module-level async Redis client fails with "Event loop is closed". Real uvicorn has one loop, so this doesn't happen in production.
  - Remove any queue jobs the test created from `voyageai:tasks:itinerary`, matching only the test's trip IDs.
- **Mocks in tests:** use `SimpleNamespace` for `request.state`, not `MagicMock`. `MagicMock` invents any attribute, so `getattr(state, "x", None)` returns something truthy and hides real behaviour.
- **Windows environment:**
  - Run Python scripts that print emoji with `PYTHONIOENCODING=utf-8`.
  - Long inline `python - <<'EOF'` heredocs sometimes fail in the Bash tool. Write the script to the scratchpad and run it from there.
  - Don't use `git stash` to compare before/after: it turned staged `git rm` deletions into unstaged ones.
  - Never `Remove-Item -Recurse -Force` a folder containing a junction/symlink (e.g. a temp worktree whose `node_modules` links to the real one): PowerShell 5.1 deletes through the link. That wiped half of `frontend/node_modules` once. Use `git worktree remove` / `cmd /c rmdir` on the link first. `npm ci` fails while the user's `npm run dev` holds native files; `npm install` restores the missing packages.
- **Local Redis is old** (no `HELLO` command). Redis clients need `protocol=2`.
- **Security findings stay out of shared pages.** The architecture artifact is shared by link, so vulnerability details go only in chat or in the local, gitignored `SECURITY_NOTES.md`. Never write an unfixed weakness into a tracked file: the repo is public.
- **The user edits plan files in the IDE at the same time.** Once, their editor saved an older buffer over my changes: ticks and notes vanished and a status line went back. Re-read a plan file right before editing it, check the edit landed, and never assume an earlier edit is still there.
- **The plan can change between sessions.** For example, voice moved from `/ws/app` to its own socket, and then to LiveKit. Read the current plan before building, not the summary in this file.
- **Only tick boxes that a test actually proved.** Leave browser- and phone-dependent boxes for the owner, and say so next to them.
- **The user's backend runs with `--reload`** on :80, so new backend code is live as soon as it's saved. Live checks hit it directly. The voice debug store is on there, so live voice checks write into `voice_test`; delete those rows and the `test_audio_folder/<session>` folder afterwards.
- **Test clips without a microphone:** Windows SAPI (`System.Speech`, voices David/Zira/Hazel, English only) can write 16 kHz mono WAVs for live STT checks. Real Hindi or Hinglish accuracy still needs a human speaker.
- **Browser voice tests:** headless Chrome can use a WAV as the microphone: `--use-fake-ui-for-media-stream --use-fake-device-for-media-stream --use-file-for-fake-audio-capture=<clip.wav>`. Use Chrome (`channel="chrome"`); headless Edge kept crashing on this machine (low RAM). Run one browser at a time.
- **WebSocket tests:** `TestClient.websocket_connect(path, headers={"origin": ...})` covers `/ws/app`. The voice tests send turns through `tests/voice_http_helper.py`. For test-only saving, create and drop a throwaway local Postgres DB (`voice_test_ci`), never the owner's `voice_test`.
- **Secrets the user gives in chat** (like the local Postgres password) go only into gitignored `.env` files, never into CLAUDE.md, plan files or memory.
- **The user's preferred workflow:**
  - Explain the plan in plain words.
  - Fix bugs and clean up before adding features.
  - Work on a branch, and don't commit until asked.
  - Report exactly what was and wasn't tested.

## Known remaining issues

- Live location history (`_user_location_history`) and tour-guide sessions are in server memory only, so they are lost on restart and not shared across processes.
- Subscription tables (`payment_models.py`) aren't used by any route yet.
- The worker sometimes logs `Job failed: Timeout reading from socket` while idle. It looks like a Redis idle timeout, logged as if a job had failed.

## Voice

- **Transport: LiveKit, with typed text as the fallback.** The old `/ws/voice` socket, the tap-to-talk recorder, the reply player and the PCM worklet are gone. Don't bring them back. Setup and settings: `docs/VOICE_SETUP.md` and `backend/livekit_voice/README.md`.
- **LiveKit agent** (`backend/livekit_voice/agent.py`): its own process and its own venv (`livekit_voice/.venv`). It hears (Sarvam STT), asks the brain over HTTP, and speaks (Sarvam TTS, `tts_live.py`). It must not import the database code.
- **The brain** is `backend/voice/` (agent, tools, language packs) and runs in the API process. `livekit_voice/brain_route.py` has `run_voice_turn` / `run_voice_control` / `run_voice_end`, with two callers:
  - `/internal/voice/*`: the LiveKit agent only, with `AGENT_INTERNAL_SECRET`. The secret is checked before any work (`tests/test_voice_internal_auth.py`).
  - `/api/voice/text/turn|control|end` (`routers/voice_text.py`): typed turns. The user comes from the session, never from the body.
  - `pipeline.decide_reply` makes the reply; `after_turn` feeds the debug store.
- **Limits:** 15 turns a minute and 100 a day per user, fail closed, shared by both callers. Typed turns also count towards `VOICE_TEXT_GLOBAL_PER_DAY`, a daily ceiling over all users (default 2000, 0 = typed turns off). When it trips, everyone gets "Voice is busy right now".
- **Frontend** (`frontend/src/voice/`):
  - `voiceEngine.ts` picks `livekit` or `text`. The backend's `MIC_OPTION` and `LIVEKIT_VOICE_ALLOWED_USERS` decide.
  - Every way LiveKit can fail (refused, blocked, no agent in 10 s, mic missing, connection lost) calls `fallBackToText`. No path may end at a dead mic.
  - `MicButton.tsx` has the one reply handler (`engine.onMessage`) for both engines: `ui_actions`, the Confirm card, Undo. Don't write a second one.
  - Typed turns get text replies only, no speech. That is intended.
- **Replies are never cached:** voice calls `synthesize_speech_sarvam(..., use_cache=False)`, because a reply can contain the user's words, which must never land in Redis (`audio:text:*`).
- **Agent:** `voice/agent.py`, OpenAI function calling through `openai_client.chat_tools`. Pages come only from `voice/pages.py` (mirrored as an allowlist in `frontend/src/voice/uiActions.ts`). `trip_id` is a hint and is ownership-checked. Memory: Redis `voice:mem:{user}:{conversation}`.
- **Language packs** (`voice/lang_packs/`) write into other modules by name (`"voice.tools.actions:AND_WORD"`, `"voice.bn_words:BN_DAY_WORDS"`), and their `CHECKS` tables load dynamically. A name that looks unused may still be a pack's target, so grep the packs for it before deleting it.
- **Test-only saving** (`voice/debug_store.py`):
  - Turns on only with `VOICE_DEBUG_STORE=true` plus `VOICE_DEBUG_DATABASE_URL`.
  - It has its own SQLAlchemy `MetaData`, never the app's `Base`, and refuses a non-local host.
  - WAVs go to `backend/test_audio_folder/` (gitignored).
  - The owner's local Postgres 17 (user `postgres`) has a `voice_test` DB. Its password is only in `backend/.env`; never write it into tracked files, docs or memory.
- **Agent failures** (`voice-errorlog`): every agent error sets `AgentResult.error_code` plus `error_detail` (HTTP status, OpenAI's error code name, Retry-After, model, attempt; or exception class + file:line + tool). Never words, tool arguments or OpenAI's body. With `VOICE_DEBUG_STORE=true`: saved in `voice_speeches.agent_error_code/agent_error_detail`, appended to `backend/logs/voice_errors.md` (gitignored, rotated at 1 MB, `voice/error_log.py`), and sent as the reply's `error_code` for the test panel. The server log gets one `agent_error=` line per failed turn.
- **The `voice` logger** gets its own handler from `install_voice_logging` (`livekit_voice/brain_route.py`), because uvicorn doesn't configure app loggers. INFO lines from other app loggers don't show.

## Roadmap: voice-first mode (next major feature)

Goal: the user can do everything by speaking as well as by tapping. Summary of the voice-first plan (v2):
- **Mic and voice turn:**
  - One floating mic button after login. It opens a LiveKit session, or the text input when LiveKit can't be used (see "Voice" above).
  - The server keeps a draft trip in Redis and finally jumps the app to the pre-filled review page (wizard step 6).
- **Tool rules:**
  - Small actions run at once, with an Undo toast.
  - Big actions (create trip, add expense, swap, regenerate, optimize, weather replan) become a server-side pending action. It runs only after "haan" or a Proceed/Confirm tap.
  - Voice never deletes trips.
  - Agent tools must call the shared services (`trip_lifecycle.create_trip_for_user`, `ownership.py`) and never re-implement logic.
- **Working method:**
  - Each step is reviewed by the user before the next one starts.
