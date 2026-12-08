-- Opening-hours check (backend/open_places.py, PLAN.md "Trip AI: open places first"): one nullable column on
-- itinerary_activities. database.init_db() adds it on startup (ALTER ... ADD COLUMN IF NOT EXISTS). Existing rows
-- stay NULL (= not checked); no backfill. Google's hours themselves are never stored in Postgres (Redis only, 5 days).

-- ---------- add (what init_db runs)
ALTER TABLE itinerary_activities ADD COLUMN IF NOT EXISTS hours_status VARCHAR(16);   -- open | NULL

-- ---------- rollback (drops the statuses; activities themselves are untouched)
-- ALTER TABLE itinerary_activities DROP COLUMN IF EXISTS hours_status;
