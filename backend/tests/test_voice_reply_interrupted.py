"""
Step 7 stage 3: a reply cut by barge-in is kept in the conversation memory as roughly the part heard + "[interrupted]".

- heard_part: the spoken text (as TTS trims it) cut at played / total audio, back to a whole word; total unknown ->
  estimated from the text; nearly all played -> the whole text; nothing played -> just the marker.
- memory: the LiveKit turn tags its saved reply with the utterance id; mark_reply_interrupted shortens only that
  entry, once; a reply that was NOT interrupted stays in full; load_memory gives the model role + content only;
  save_turn keeps the tags of earlier entries.
- /internal/voice/reply_interrupted: refused without the secret (403) or through a proxy (404), bad bodies 422,
  never logs the words; /internal/voice/turn tags the reply it saved.
No real DB, Redis or AI: brain_route's router alone, a small in-memory Redis with WATCH / MULTI, fakes for the turn.

Run from backend/: python -m tests.test_voice_reply_interrupted
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import dotenv  # noqa: E402

dotenv.load_dotenv = lambda *a, **k: False   # never the real .env
os.environ["DATABASE_URL"] = "postgresql://fake:fake@127.0.0.1:1/fake"   # never connected
os.environ["LIVEKIT_FAST"] = "0"
SECRET = "test-secret-not-real"
os.environ["AGENT_INTERNAL_SECRET"] = SECRET

import redis as redis_lib  # noqa: E402

PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}  {detail}")


class FakeRedis:
    """get / setex / delete, and pipeline() with watch / multi / execute (a write by someone else between watch and
    execute raises WatchError, as Redis does)."""
    def __init__(self):
        self.data, self.version, self.writes = {}, {}, 0

    def get(self, key):
        v = self.data.get(key)
        return v.encode() if isinstance(v, str) else v

    def setex(self, key, ttl, value):
        self.data[key] = value
        self.version[key] = self.version.get(key, 0) + 1
        self.writes += 1

    def delete(self, key):
        self.data.pop(key, None)

    def pipeline(self):
        return FakePipe(self)


class FakePipe:
    def __init__(self, r):
        self.r, self.watched, self.queued, self.buffer = r, {}, None, []
        self.before_execute = None   # test hook: another writer between watch and execute

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def watch(self, key):
        self.watched = {key: self.r.version.get(key, 0)}

    def unwatch(self):
        self.watched = {}

    def get(self, key):
        return self.r.get(key)

    def multi(self):
        self.buffer = []

    def setex(self, key, ttl, value):
        self.buffer.append((key, ttl, value))

    def execute(self):
        if FakePipe.interfere:
            hook, FakePipe.interfere = FakePipe.interfere, None
            hook()
        for key, v in self.watched.items():
            if self.r.version.get(key, 0) != v:
                self.buffer = []
                raise redis_lib.WatchError()
        for key, ttl, value in self.buffer:
            self.r.setex(key, ttl, value)
        self.buffer, self.watched = [], {}
        return [True]


FakePipe.interfere = None

import redis_client  # noqa: E402

fake = FakeRedis()
redis_client.redis_conn = fake

from voice import agent as va  # noqa: E402

U, C = "usr_barge_test", "voice-barge-test"
KEY = f"voice:mem:{U}:{C}"
REPLY = ("Hawa Mahal ko Maharaja Sawai Pratap Singh ne 1799 mein banwaya tha. "
         "Yeh Jaipur ke purane shehar mein hai.")


def raw():
    return json.loads(fake.data.get(KEY) or "[]")


print("== heard_part")
h = va.heard_part(REPLY, 0, 6000)
check("nothing played -> just the marker", h == "[interrupted]", h)
h = va.heard_part(REPLY, 3000, 6000)
heard = h[:-len(" [interrupted]")]
check("half played -> about half the text + marker", h.endswith(" [interrupted]") and
      0.35 * len(REPLY) <= len(heard) <= 0.5 * len(REPLY), (len(heard), len(REPLY)))
check("cut back to a whole word (a prefix of the reply ending at a word end)",
      REPLY.startswith(heard) and REPLY[len(heard):len(heard) + 1] in (" ", ".", ","), repr(heard[-12:]))
check("nearly all played -> the whole reply + marker", va.heard_part(REPLY, 5950, 6000) == REPLY + " [interrupted]")
est = va.heard_part(REPLY, 2000, None)
n_est = len(est) - len(" [interrupted]")
expect = len(REPLY) * 2000 / (len(REPLY) * va.TTS_MS_PER_CHAR)
check("total unknown -> estimated from the text (55 ms a character)", abs(n_est - expect) <= 12, (n_est, expect))
check("total unknown, more already arrived -> uses that", len(va.heard_part(REPLY, 2000, None, received_ms=20000))
      < len(est), va.heard_part(REPLY, 2000, None, received_ms=20000))
long_reply = "Pehla vakya yahan hai. " * 40
spoken = va.heard_part(long_reply, 10 ** 6, 10 ** 6)
check("the spoken part is what TTS speaks (trimmed at 480 chars)", len(spoken) <= 480 + len(" [interrupted]"),
      len(spoken))

print("== memory: tag, interrupt, a normal reply in full")
va.save_turn(fake, U, C, "Hawa Mahal kisne banwaya?", REPLY)
check("turn saved", raw()[-1]["content"] == REPLY)
check("tag: the last reply gets the utterance id", va.tag_last_reply(fake, U, C, "utt-001", REPLY) and
      raw()[-1].get("utt") == "utt-001")
check("tag: a different text (reply not saved, e.g. an ack) -> no tag",
      not va.tag_last_reply(fake, U, C, "utt-009", "Ek second."))
check("load_memory: role + content only (no utt)", va.load_memory(fake, U, C) ==
      [{"role": "user", "content": "Hawa Mahal kisne banwaya?"}, {"role": "assistant", "content": REPLY}])
SECOND = "Aapki teen trips hain: Jaipur, Kerala aur Goa. Kaunsi kholun?"
va.save_turn(fake, U, C, "meri trips dikhao", SECOND)
va.tag_last_reply(fake, U, C, "utt-002", SECOND)
check("save_turn keeps the earlier entry's tag", raw()[1].get("utt") == "utt-001" and raw()[3].get("utt") == "utt-002",
      raw())
res = va.mark_reply_interrupted(fake, U, C, "utt-001", 3000, 6000)
mem = raw()
check("interrupt utt-001: found, that entry shortened + marker", res["found"] and
      mem[1]["content"].endswith(" [interrupted]") and len(mem[1]["content"]) < len(REPLY), (res, mem[1]))
check("the counts: kept chars < total chars", 0 < res["kept_chars"] < res["total_chars"] == len(REPLY), res)
check("the user's words untouched", mem[0]["content"] == "Hawa Mahal kisne banwaya?" and
      mem[2]["content"] == "meri trips dikhao")
check("a reply that was NOT interrupted stays in full", mem[3]["content"] == SECOND, mem[3])
again = va.mark_reply_interrupted(fake, U, C, "utt-001", 100, 6000)
check("a second report for the same reply changes nothing", again["found"] and raw()[1] == mem[1], raw()[1])
check("unknown utterance -> not found, nothing written", not va.mark_reply_interrupted(fake, U, C, "utt-077", 1, 2)["found"])
check("load_memory hands the model the shortened text, no tags",
      va.load_memory(fake, U, C)[1] == {"role": "assistant", "content": mem[1]["content"]})
w = fake.writes
FakePipe.interfere = lambda: va.save_turn(fake, U, C, "aur Goa?", "Goa ke liye...")   # a turn saves meanwhile
res = va.mark_reply_interrupted(fake, U, C, "utt-002", 1000, 3500)
mem = raw()
check("a turn saving at the same moment: retried, both kept", res["found"] and mem[-1]["content"] == "Goa ke liye..."
      and mem[3]["content"].endswith("[interrupted]"), [m["content"][:20] for m in mem])
check("memory still capped at 10 turns", len(raw()) <= va.MEMORY_TURNS * 2)

print("== /internal/voice/reply_interrupted and the turn's tag")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from livekit_voice import brain_route  # noqa: E402


async def no_limits(user_id):
    return None


brain_route._check_rate_limits = no_limits
brain_route._demo_voice_message = lambda *a, **k: None
brain_route._resolve_trip = lambda *a, **k: None


def fake_decide(ctx, result):   # the agent: answers and saves the turn as run_agent does
    result.reply_text, result.ui_actions, result.action, result.llm_ms = REPLY, [], "answer", 5
    va.save_turn(fake, ctx.user_id, ctx.conversation_id, result.text, REPLY)


brain_route.pipeline.decide_reply = fake_decide
logs = []


class Grab(logging.Handler):
    def emit(self, r):
        logs.append(r.getMessage())


logging.getLogger("voice").addHandler(Grab())   # brain_route gives "voice" its own handler: nothing reaches root
app = FastAPI()
app.include_router(brain_route.router)
fake.data.clear()
body = {"user_id": U, "conversation_id": C, "utterance_id": "utt-004", "played_ms": 2500, "total_ms": 6000}
with TestClient(app) as client:
    r = client.post("/internal/voice/turn", headers={"x-agent-secret": SECRET},
                    json={"user_id": U, "conversation_id": C, "utterance_id": "utt-003+utt-004",
                          "text": "Hawa Mahal kisne banwaya?", "audio_ms": 1500})
    check("turn: 200 ok", r.status_code == 200 and r.json().get("ok"), r.text[:200])
    check("turn: its saved reply tagged with the last piece's id (utt-004)", raw()[-1].get("utt") == "utt-004", raw())
    r = client.post("/internal/voice/reply_interrupted", json=body)
    check("no secret -> 403", r.status_code == 403, r.status_code)
    r = client.post("/internal/voice/reply_interrupted", json=body,
                    headers={"x-agent-secret": SECRET, "x-forwarded-for": "1.2.3.4"})
    check("through a proxy -> 404", r.status_code == 404, r.status_code)
    for name, bad in (("negative played_ms", {**body, "played_ms": -1}), ("missing utterance_id",
                      {k: v for k, v in body.items() if k != "utterance_id"}), ("total_ms 0", {**body, "total_ms": 0})):
        r = client.post("/internal/voice/reply_interrupted", json=bad, headers={"x-agent-secret": SECRET})
        check(f"{name} -> 422", r.status_code == 422, r.status_code)
    check("refused requests changed nothing", raw()[-1]["content"] == REPLY)
    logs.clear()
    r = client.post("/internal/voice/reply_interrupted", json=body, headers={"x-agent-secret": SECRET})
    check("accepted: 200, found", r.status_code == 200 and r.json() == {"ok": True, "found": True}, r.text)
    check("memory: shortened + [interrupted]", raw()[-1]["content"].endswith(" [interrupted]") and
          raw()[-1]["content"] != REPLY, raw()[-1])
    line = [l for l in logs if "reply_interrupted" in l]
    words = [w for w in REPLY.replace(".", " ").split() if len(w) > 3]
    check("logged with counts, never the words", line and "kept=" in line[0] and
          not any(w in line[0] for w in words), line)
    r = client.post("/internal/voice/reply_interrupted", json={**body, "utterance_id": "utt-099"},
                    headers={"x-agent-secret": SECRET})
    check("unknown utterance: 200, found false", r.json() == {"ok": True, "found": False}, r.text)

print("== voice/pipeline.py untouched")
import subprocess  # noqa: E402
diff = subprocess.run(["git", "diff", "--stat", "HEAD", "--", "voice/pipeline.py"], cwd=BACKEND,
                      capture_output=True, text=True).stdout.strip()
check("voice/pipeline.py unchanged", diff == "", diff)

os.environ.pop("AGENT_INTERNAL_SECRET", None)
print(f"\n{PASS}/{PASS + FAIL} passed" if not FAIL else f"\n{FAIL} FAILED, {PASS} passed")
sys.exit(1 if FAIL else 0)
