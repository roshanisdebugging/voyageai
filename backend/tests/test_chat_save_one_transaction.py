"""A chat exchange (user message + reply) is saved in one transaction. Run from backend/: python -m tests.test_chat_save_one_transaction"""
import contextlib

from tests.fake_billing_setup import check, finish   # keeps the real database and Redis out of this

import tour_guide_service as tgs

log = []


class FakeConn:
    def execute(self, statement, params=None):
        log.append(("execute", params))


class FakeEngine:
    @contextlib.contextmanager
    def begin(self):
        log.append(("begin", None))
        yield FakeConn()
        log.append(("commit", None))


tgs.engine = FakeEngine()
tgs._save_exchange("user_1", "hello", "hi there", "local", "trip_1", {"chips": ["a"]})
steps = [name for name, _ in log]
check("one transaction", steps == ["begin", "execute", "commit"])
rows = log[1][1]
check("both messages are in it, in order", [r["role"] for r in rows] == ["user", "assistant"]
      and [r["content"] for r in rows] == ["hello", "hi there"])
check("each has its own id, the user, trip and mode", len({r["id"] for r in rows}) == 2
      and all(r["user_id"] == "user_1" and r["trip_id"] == "trip_1" and r["mode"] == "local" for r in rows))
check("the reply carries its payload, the user message none", rows[1]["meta"] == '{"chips": ["a"]}' and rows[0]["meta"] == "{}")

log.clear()
tgs._save_exchange("guest_abc", "hello", "hi", "local", None, {})
check("a guest is skipped", log == [])

tgs.engine = type("Broken", (), {"begin": lambda self: (_ for _ in ()).throw(RuntimeError("down"))})()
tgs._save_exchange("user_1", "hello", "hi", "local", None, {})
check("a database error never breaks chat", True)
finish()
