"""
Step 9 item 6: no user words in any backend log (the canary test).

A unique phrase is said (the turn's transcript) and comes back in the reply (the LLM, faked, repeats it). It goes
through the REAL LiveKit brain route and the REAL brain (pipeline.decide_reply -> run_agent: memory, the reply's
language, the route's log lines), with these cases: a plain reply, an LLM error, an LLM crash (traceback logged), a
turn with a trip, location and place. Every log record of every logger at every level (DEBUG included), and stdout /
stderr, must not contain the phrase or any of its words. A check that the capture works: the phrase IS in the reply
sent back, and a deliberate test log line with it IS caught.
The agent-side canary (fake STT, brain and TTS) is in livekit_voice/test_agent_hardening.py.

Run from backend/: python -m tests.test_voice_privacy
"""
import contextlib
import io
import logging
import sys

from tests import voice_route_harness as H  # noqa: E402  (first: patches .env, DB, Redis and the LLM)

PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}  {detail}")


CANARY = "Zubrovka Quillfeather Marmalade"
WORDS = [w.lower() for w in CANARY.split()]
records = []


class Grab(logging.Handler):
    def emit(self, r):
        try:
            text = r.getMessage()
        except Exception:
            text = str(r.msg)
        records.append(logging.Formatter("%(message)s").format(r) or text)   # what a real handler writes
        r.exc_text = None if r.exc_info else r.exc_text   # (a formatter caches exc_text; keep the record as it was)


root = logging.getLogger()
root.addHandler(Grab())
root.setLevel(logging.DEBUG)
for name in list(logging.root.manager.loggerDict):   # loggers that don't propagate would escape the root handler
    lg = logging.getLogger(name)
    lg.setLevel(logging.DEBUG)
    if not lg.propagate:
        lg.addHandler(Grab())


def leaked(text: str) -> list:
    low = text.lower()
    return [w for w in WORDS if w in low]


H.seed_trips()
out, err = io.StringIO(), io.StringIO()
replies = []
cases = []


def say_back(messages):
    return {"content": f"Aapne kaha {CANARY}. Theek hai.", "tool_calls": []}


def llm_error(messages):
    from openai_client import LLMError
    raise LLMError(f"model refused: {CANARY}", status=400, code="bad_request", model="x")


def llm_crash(messages):
    raise RuntimeError(f"boom {CANARY}")


with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), H.TestClient(H.app) as client:
    for label, fn, extra in (
            ("plain reply", say_back, {}),
            ("with trip, location, place, language", say_back,
             {"trip_id": H.OWN_TRIP, "screen": "/details/ChIJcanary", "voice_language": "hi",
              "location": {"lat": 26.9, "lng": 75.8, "accuracy_m": 30},
              "screen_place": {"place_id": "ChIJcanary", "name": CANARY, "address": CANARY}}),
            ("LLM error", llm_error, {}),
            ("LLM crash (traceback)", llm_crash, {})):
        H.LLM["fn"] = fn
        r = H.post_turn(client, H.turn_body(text=f"Mujhe {CANARY} ke baare mein batao", **extra))
        cases.append((label, r.status_code, r.json() if r.status_code == 200 else r.text[:200]))
    logging.getLogger("voice").info("capture self-check %s", CANARY)   # must be caught (proves the capture works)

print("== the turns ran")
for label, status, body in cases:
    check(f"{label}: 200", status == 200, body)
check("the phrase reached the brain and came back in the reply (the user gets it)",
      CANARY in str(cases[0][2].get("reply", {}).get("reply_text", "")), cases[0][2])
check("the LLM was called for every case", H.LLM["calls"] >= 4, H.LLM["calls"])
check("capture self-check: a deliberate line with the phrase IS caught", any(leaked(t) for t in records))

print("== no words in any log")
real = [t for t in records if "capture self-check" not in t]
hits = [t[:160] for t in real if leaked(t)]
check(f"{len(real)} log records (all loggers, DEBUG and up, tracebacks included): none has the phrase or a word of it",
      not hits, hits[:3])
check("stdout has none of it", not leaked(out.getvalue()), out.getvalue()[:300])
check("stderr has none of it", not leaked(err.getvalue()), err.getvalue()[:300])
check("there were log records to check (the route's [VOICE] lines)", any("[VOICE] livekit turn=" in t for t in real),
      real[:5])
crash = [t for t in real if "turn crashed in the agent" in t]
check("the crash traceback is still logged: frames (file + line) and the type, message hidden",
      crash and 'File "' in crash[0] and "line " in crash[0] and "RuntimeError: (message hidden)" in crash[0],
      crash[0][-300:] if crash else "no crash record")

print(f"\n{PASS}/{PASS + FAIL} passed" if not FAIL else f"\n{FAIL} FAILED, {PASS} passed")
sys.exit(1 if FAIL else 0)
