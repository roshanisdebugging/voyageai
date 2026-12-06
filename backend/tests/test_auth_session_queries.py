"""A session-cache miss reads the user in one query and commits only when something changed.
Run from backend/: python -m tests.test_auth_session_queries"""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import event

from tests.fake_billing_setup import check, database, finish, new_user, real_get_session_user   # also installs the temporary database

import auth
import redis_client
from models_db import SessionModel, UserPreferencesModel, UserProfileModel

redis_client.redis_conn = None    # no cache: every call is a miss

NOW = datetime.now(timezone.utc)
iso = lambda dt: dt.isoformat()


def make_session(user, last_used_ago, profile=True):
    new_user(user)
    token = f"token_{uuid.uuid4().hex}"
    with database.SessionLocal() as db:
        if profile:
            db.add(UserProfileModel(user_id=user, first_name="T", created_at=iso(NOW), updated_at=iso(NOW)))
            db.add(UserPreferencesModel(user_id=user, budget_level="MODERATE", created_at=iso(NOW), updated_at=iso(NOW)))
        db.add(SessionModel(id=f"sid_{user}", token_hash=auth.hash_token(token), user_id=user, created_at=iso(NOW),
                            expires_at=iso(NOW + timedelta(days=30)), last_used_at=iso(NOW - last_used_ago)))
        db.commit()
    return token


def lookup(token):
    statements, commits = [], []
    run = lambda conn, cursor, statement, *rest: statements.append(statement)
    done = lambda conn: commits.append(1)
    event.listen(database.engine, "before_cursor_execute", run)
    event.listen(database.engine, "commit", done)
    try:
        with database.SessionLocal() as db:
            result = real_get_session_user(db, token)
    finally:
        event.remove(database.engine, "before_cursor_execute", run)
        event.remove(database.engine, "commit", done)
    return result, len(statements), len(commits)


(user, profile, prefs), selects, commits = lookup(make_session("ann", timedelta(minutes=1)))
check("a recently used session: 1 query, no commit", (selects, commits) == (1, 0))
check("and it still returns the user, profile and preferences",
      user.id == "ann" and profile.firstName == "T" and prefs.budgetLevel == "MODERATE")

_, selects, commits = lookup(make_session("bob", timedelta(minutes=10)))
check("a session unused for 10 minutes is refreshed with one commit", commits == 1)
with database.SessionLocal() as db:
    check("and last_used_at moved", db.query(SessionModel).filter_by(id="sid_bob").one().last_used_at > iso(NOW - timedelta(minutes=5)))

(user, profile, prefs), selects, commits = lookup(make_session("cat", timedelta(minutes=1), profile=False))
check("a missing profile and preferences are created, with a commit", commits == 1 and profile.firstName == "Traveler")
with database.SessionLocal() as db:
    check("and saved", db.query(UserProfileModel).filter_by(user_id="cat").count() == 1
          and db.query(UserPreferencesModel).filter_by(user_id="cat").count() == 1)

finish()
