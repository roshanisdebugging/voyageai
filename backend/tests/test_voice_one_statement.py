"""
LiveKit fast path: ownership + trip context in ONE statement (voice.context.load_owned_one_statement).

Part 1 (always, needs the local Postgres in VOICE_TEST_PG_ADMIN_URL or VOICE_DEBUG_DATABASE_URL): a throwaway
database "voice_onestmt_ci" (created and dropped here). Checks:
  - the context is exactly what load() builds (every field, every activity in order, the prompt text), on trips
    whose activity rows were updated (so "WHERE day_id" order differs from insert order), float expenses, a day
    that is today, a trip without an itinerary, unparseable JSON, two itineraries, the trip_ prefix either way;
  - another user's trip, a deleted trip, bad ids, no trip -> (None, None), never partial data;
  - one statement; the autocommit connection is put back (autocommit off) before it returns to the pool, also
    after an error; if that reset fails the connection is invalidated (closed), never reused;
  - brain_route._prefetch uses it (owner -> trip + context; someone else -> nothing).
Part 2 (python -m tests.test_voice_one_statement --real): READ-ONLY on the real DATABASE_URL: every trip, the
old path vs the new one, and each trip asked for by a different user. Prints counts only (no ids, no names).
Run from backend/:  python -m tests.test_voice_one_statement [--real]
"""
import os
import sys
from datetime import timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(BACKEND_DIR)

from sqlalchemy import create_engine, event, text  # noqa: E402
from sqlalchemy.engine import make_url  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

REAL = "--real" in sys.argv
ok_all = True


def check(cond, msg):
    global ok_all
    ok_all &= bool(cond)
    print(("  PASS " if cond else "  FAIL ") + msg)


def same(old, new):
    """Every field of two TripContexts (dataclass equality: activities and days in order) and the prompt text."""
    from voice import context as C
    return old == new and C.prompt_text(old) == C.prompt_text(new)


if REAL:
    import database  # the real DATABASE_URL from backend/.env (read-only below)
    from models_trip import TripModel
    from voice import context as C
    assert C.one_statement_supported(), "the real database is not Postgres"
    with database.SessionLocal() as db:
        trips = [(t.id, t.user_id) for t in db.query(TripModel.id, TripModel.user_id).limit(2000).all()]
    users = sorted({u for _, u in trips})
    print(f"Part 2: real data, read-only: {len(trips)} trips of {len(users)} users")
    match = other_none = 0
    for tid, uid in trips:
        old = C.load(uid, tid)
        row, new = C.load_owned_one_statement(uid, tid)
        match += bool(row is not None and row.id == tid and same(old, new))
        stranger = next((u for u in users if u != uid), "usr_nobody_test")
        other_none += C.load_owned_one_statement(stranger, tid) == (None, None)
    check(match == len(trips), f"same context as load() for {match}/{len(trips)} trips (row by row, prompt text too)")
    check(other_none == len(trips), f"asked for by a different user: nothing returned for {other_none}/{len(trips)}")
    print("\nALL PASS" if ok_all else "\nSOME CHECKS FAILED")
    sys.exit(0 if ok_all else 1)


# ---------------------------------------------------------------- Part 1: throwaway local Postgres
def _local_admin_url():
    raw = os.getenv("VOICE_TEST_PG_ADMIN_URL")
    if not raw:
        from dotenv import dotenv_values  # one value only
        raw = (dotenv_values(BACKEND_DIR / ".env").get("VOICE_DEBUG_DATABASE_URL") or "").strip()
        if raw:
            raw = make_url(raw).set(database="postgres").render_as_string(hide_password=False)
    if raw and (make_url(raw).host or "") in ("localhost", "127.0.0.1", "::1"):
        return raw
    return None


ADMIN_URL = _local_admin_url()
if not ADMIN_URL:
    print("SKIP: no local Postgres (set VOICE_TEST_PG_ADMIN_URL)")
    sys.exit(1)
CI_DB = "voice_onestmt_ci"
CI_URL = make_url(ADMIN_URL).set(database=CI_DB).render_as_string(hide_password=False)
admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
with admin.connect() as c:
    c.execute(text(f"DROP DATABASE IF EXISTS {CI_DB}"))
    c.execute(text(f"CREATE DATABASE {CI_DB}"))

import dotenv  # noqa: E402
dotenv.load_dotenv = lambda *a, **k: False   # database.py must not load the real .env over this test
import database  # noqa: E402
# Same pool behaviour as the app (pre-ping on), pool of 1 so the next checkout is the SAME connection.
database.engine = create_engine(CI_URL, pool_pre_ping=True, pool_size=1, max_overflow=0)
database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=database.engine)
import models_db, models_trip, models_itinerary, models_package, models_place  # noqa: E402,F401
database.Base.metadata.create_all(bind=database.engine)

from models_db import AuthUserModel  # noqa: E402
from models_trip import TripModel  # noqa: E402
from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel  # noqa: E402
from models_package import TripExpenseModel  # noqa: E402
from trip_lifecycle import today_ist  # noqa: E402
from voice import context as C  # noqa: E402

TODAY = today_ist()
NOW = "2026-12-03T00:00:00"


def seed():
    with database.SessionLocal() as db:
        for u in ("usr_one", "usr_two"):
            db.add(AuthUserModel(id=u, provider="test", provider_user_id=u, created_at=NOW, last_login_at=NOW))
        db.flush()

        def trip(tid, uid, title, dest='{"name": "Jaipur"}', budget='{"targetAmount": 30000}', status="READY"):
            db.add(TripModel(id=tid, user_id=uid, title=title, start_date=str(TODAY - timedelta(days=1)),
                             end_date=str(TODAY + timedelta(days=2)), destination_json=dest, travelers_json="[]",
                             budget_json=budget, itinerary_status=status, created_at=NOW, updated_at=NOW))

        def itinerary(iid, tid, days):
            db.flush()
            db.add(ItineraryModel(id=iid, trip_id=tid, created_at=NOW, updated_at=NOW))
            db.flush()
            for dn, acts in days:   # given out of day order on purpose
                did = f"{iid}_d{dn}"
                db.add(ItineraryDayModel(id=did, itinerary_id=iid, day_number=dn,
                                         date=str(TODAY + timedelta(days=dn - 2)), title=f"Day {dn}"))
                db.flush()
                for k, (title, loc) in enumerate(acts):
                    db.add(ItineraryActivityModel(id=f"{did}_a{k}", day_id=did, time_slot="10:00 AM", title=title,
                                                  location_name=loc))
            db.flush()

        trip("trip_aaa111", "usr_one", "Jaipur getaway " + "x" * 100)
        itinerary("it_a", "trip_aaa111", [
            (3, [("Nahargarh Fort sunset walk with a very long title that is cut at 48", "Nahargarh"), ("Chokhi Dhani", None)]),
            (1, [("Hawa Mahal", "Hawa Mahal, Jaipur"), ("City Palace", "City Palace"), ("Jantar Mantar", "")]),
            (2, [("Amber Fort", "Amer"), ("Jal Mahal", "Jal Mahal"), ("Bapu Bazaar", "Bapu Bazaar")])])
        for i, amt in enumerate([0.1, 0.2, 0.7, 1999.99, 0.3]):
            db.add(TripExpenseModel(id=f"ex_a{i}", trip_id="trip_aaa111", title="e", amount=amt, created_at=NOW))
        trip("bbb222", "usr_one", "Kerala", dest="not json", budget="{}", status="GENERATING")   # no "trip_" prefix
        trip("trip_ccc333", "usr_two", "Goa")
        itinerary("it_c", "trip_ccc333", [(1, [("Baga Beach", "Baga")])])
        db.add(TripExpenseModel(id="ex_c0", trip_id="trip_ccc333", title="e", amount=500.0, created_at=NOW))
        trip("trip_ddd444", "usr_one", "Two itineraries")
        itinerary("it_d1", "trip_ddd444", [(1, [("One", "x")]), (2, [])])
        itinerary("it_d2", "trip_ddd444", [(1, [("Other", "y")])])
        trip("trip_eee555", "usr_one", "To be deleted")
        itinerary("it_e", "trip_eee555", [(1, [("Gone", "z")])])
        db.commit()
        # A row moved to another day and back gets a new index entry at the end (a non-HOT update): "WHERE day_id"
        # now returns day 1 in a different order than inserted. Plus plain (HOT) updates.
        db.execute(text("UPDATE itinerary_activities SET day_id = 'it_a_d2' WHERE id = 'it_a_d1_a0'"))
        db.execute(text("UPDATE itinerary_activities SET day_id = 'it_a_d1' WHERE id = 'it_a_d1_a0'"))
        db.execute(text("UPDATE itinerary_activities SET is_done = true WHERE id IN ('it_a_d1_a0', 'it_a_d2_a1')"))
        db.execute(text("UPDATE itinerary_activities SET title = title || ' ' WHERE id = 'it_a_d3_a0'"))
        db.commit()


seed()

statements = []
event.listen(database.engine, "before_cursor_execute", lambda *a, **k: statements.append(1))

print("1. Same context as load() (every field, every activity in order, prompt text)")
for uid, tid, label in [("usr_one", "trip_aaa111", "itinerary with updated rows, float expenses, today"),
                        ("usr_one", "bbb222", "no itinerary, bad destination JSON, no budget"),
                        ("usr_two", "trip_ccc333", "another user's own trip"),
                        ("usr_one", "trip_ddd444", "two itineraries (LIMIT 1), an empty day")]:
    old = C.load(uid, tid)
    statements.clear()
    row, new = C.load_owned_one_statement(uid, tid)
    check(row is not None and row.id == tid and same(old, new), f"{label}: same as load()")
    check(len(statements) == 1, f"{label}: one statement ({len(statements)})")
old = C.load("usr_one", "trip_aaa111")
check(old.today_day == 2 and [a.title for a in old.activities if a.day_number == 1][0] != "Hawa Mahal",
      "the data really is in a non-insert order (today = day 2; day 1 starts with an updated row moved to the end)")
check(abs(old.spent - sum([0.1, 0.2, 0.7, 1999.99, 0.3])) < 1e-9, "spent summed as before")
check(C.load_owned_one_statement("usr_one", "aaa111")[1] == old and
      C.load_owned_one_statement("usr_one", "trip_bbb222")[0].id == "bbb222", "trip_ prefix accepted either way")
row, _ = C.load_owned_one_statement("usr_one", "trip_aaa111")
check((row.title, row.start_date, row.end_date) == ("Jaipur getaway " + "x" * 100, str(TODAY - timedelta(days=1)),
                                                     str(TODAY + timedelta(days=2))), "trip fields for TripInfo")

print("2. Not the user's / deleted / bad id / no trip -> (None, None), never partial data")
check(C.load_owned_one_statement("usr_one", "trip_ccc333") == (None, None), "another user's trip: nothing")
check(C.load_owned_one_statement("usr_two", "trip_aaa111") == (None, None), "and the other way round: nothing")
check(C.load_owned_one_statement("usr_one", "trip_eee555")[1] is not None, "trip to delete: there before")
with database.SessionLocal() as db:   # as trips:delete
    db.query(ItineraryModel).filter(ItineraryModel.trip_id == "trip_eee555").delete()
    db.query(TripModel).filter(TripModel.id == "trip_eee555", TripModel.user_id == "usr_one").delete()
    db.commit()
check(C.load_owned_one_statement("usr_one", "trip_eee555") == (None, None), "deleted trip: nothing")
for bad in ["", "   ", "trip_", "nope", "'; DROP TABLE trips; --", "x" * 500, "trip_aaa111' OR '1'='1"]:
    check(C.load_owned_one_statement("usr_one", bad) == (None, None), f"bad id {bad[:24]!r}: nothing")
check(C.load_owned_one_statement("usr_one", None) == (None, None), "no trip: nothing")
check(C.load_owned_one_statement("", "trip_aaa111") == (None, None), "no user: nothing")
with database.engine.connect() as c:
    check(c.execute(text("SELECT count(*) FROM trips")).scalar() == 4, "trips table intact after the bad ids")

print("3. The autocommit connection never returns to the pool as autocommit")
seen, levels = [], []
real_connect = database.engine.connect
def spy_connect():
    conn = real_connect()
    seen.append(conn.connection.dbapi_connection)
    levels.append(seen[-1].isolation_level)
    return conn
database.engine.connect = spy_connect
C.load_owned_one_statement("usr_one", "trip_aaa111")
database.engine.connect = real_connect
check(seen and seen[-1].autocommit is False and not seen[-1].closed, "after the read: autocommit off, connection kept")
check(seen[-1].isolation_level == levels[-1], f"isolation level untouched ({levels[-1]} -> {seen[-1].isolation_level})")
with database.SessionLocal() as db:   # the same pooled connection (pool of 1): writes are transactional again
    check(db.connection().connection.dbapi_connection is seen[-1], "next session gets that same connection")
    db.add(TripExpenseModel(id="ex_rollback", trip_id="trip_aaa111", title="e", amount=1.0, created_at=NOW))
    db.flush()
    db.rollback()
with database.engine.connect() as c:
    check(c.execute(text("SELECT count(*) FROM trip_expenses WHERE id = 'ex_rollback'")).scalar() == 0,
          "a write then rollback on it is really rolled back (not autocommitted)")
# an error during the read: raised to the caller, connection still reset
good_sql = C.ONE_STATEMENT_SQL
C.ONE_STATEMENT_SQL = "SELECT * FROM no_such_table_here"
seen.clear(); database.engine.connect = spy_connect
try:
    C.load_owned_one_statement("usr_one", "trip_aaa111")
    raised = False
except Exception:
    raised = True
database.engine.connect = real_connect
C.ONE_STATEMENT_SQL = good_sql
check(raised and seen[-1].autocommit is False and not seen[-1].closed, "error in the read: raised, connection reset")
check(C.load_owned_one_statement("usr_one", "trip_aaa111")[1] == old, "the pool works after the error")
# the reset itself fails -> the connection is invalidated (closed), never reused
from sqlalchemy.engine import Connection  # noqa: E402
real_rollback = Connection.rollback
def broken_rollback(self):
    raise RuntimeError("reset failed")
Connection.rollback = broken_rollback
seen.clear(); database.engine.connect = spy_connect
C.load_owned_one_statement("usr_one", "trip_aaa111")
database.engine.connect = real_connect
Connection.rollback = real_rollback
check(seen[-1].closed != 0, "reset failed: that connection was invalidated (closed)")
with database.SessionLocal() as db:
    dbapi = db.connection().connection.dbapi_connection
    check(dbapi is not seen[-1] and dbapi.autocommit is False, "the next checkout is a new, normal connection")

print("4. brain_route._prefetch uses it")
from livekit_voice import brain_route as BR  # noqa: E402
t, c = BR._start_prefetch("trip_aaa111", "usr_one")
trip, ctx = t.result(10), c.result(10)
check(trip is not None and trip.id == "trip_aaa111" and trip.title == ("Jaipur getaway " + "x" * 100)[:120]
      and ctx == old, "owner: TripInfo + the same context")
t, c = BR._start_prefetch("trip_aaa111", "usr_two")
check(t.result(10) is None and c.result(10) is None, "someone else: no trip, no context")
t, c = BR._start_prefetch(None, "usr_one")
check(t.result(10) is None and c.result(10) is None, "no trip id: nothing")

database.engine.dispose()
with admin.connect() as c:
    c.execute(text(f"DROP DATABASE IF EXISTS {CI_DB}"))
admin.dispose()
print("\nALL PASS" if ok_all else "\nSOME CHECKS FAILED")
sys.exit(0 if ok_all else 1)
