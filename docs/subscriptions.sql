-- Paid plans (backend/payment_models.py, backend/billing/): six new tables.
-- database.init_db() creates them on startup (create_all) and inserts the plan catalogue (billing/seed.py).
-- The column definitions live in payment_models.py.

-- ---------- add (what init_db runs)
-- subscription_plans, plan_features, user_subscriptions, usage_events, payments, webhook_events

-- ---------- rollback (drops all billing data, including payment records)
-- DROP TABLE IF EXISTS webhook_events;
-- DROP TABLE IF EXISTS payments;
-- DROP TABLE IF EXISTS usage_events;
-- DROP TABLE IF EXISTS user_subscriptions;
-- DROP TABLE IF EXISTS plan_features;
-- DROP TABLE IF EXISTS subscription_plans;

-- ---------- rollback of complimentary plans only (backend/scripts/grant_complimentary.py)
-- DELETE FROM user_subscriptions WHERE gateway = 'MANUAL';
