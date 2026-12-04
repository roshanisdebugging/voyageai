"""
Parallel cost guard + answer (LiveKit fast path only): voice_answer(fast=True) while the Gemini skip is on starts the
OpenAI answer alongside the guard, and uses it only after the guard allows.

Offline: fake guard, fake OpenAI (_voice_llm_result), fake Gemini, fake history; the Gemini skip state is faked
(no Redis, no DB, no network). Run from backend/:  python -m tests.test_voice_parallel_answer

Cases: guard refuses while the answer is still running / after it finished; guard allows slowly; guard times out
(unknown); answer fails + guard allows / refuses; pool full -> today's order; Gemini not skipped -> old path;
timings/prices question -> old path; emergency -> answered as today; fast=False -> no parallel; refused turns leave
no answer text in logs or history; slots always released.
"""
import io
import logging
import sys
import threading
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tour_guide_service as tgs  # noqa: E402

FAILS = []


def check(name, cond, detail=""):
    print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else f"  -> {detail}"))
    if not cond:
        FAILS.append(name)


SECRET = "Zebrasecret answer one. Zebrasecret two. Three."
calls = []      # (kind, start, end, thread)
saved = []
state = {"answer_s": 0.2, "answer": (SECRET, None), "guard_s": 0.1, "guard": (True, "PASSED_TO_LLM", ""),
         "skip": "grounded:http_429"}


def fake_llm_result(q, sp):
    t0 = time.perf_counter()
    time.sleep(state["answer_s"])
    calls.append(("openai", t0, time.perf_counter(), threading.current_thread().name))
    return state["answer"]


def fake_guard(q):
    t0 = time.perf_counter()
    time.sleep(state["guard_s"])
    calls.append(("guard", t0, time.perf_counter(), threading.current_thread().name))
    return state["guard"]


def fake_gem(q, sp, grounded):
    calls.append(("grounded" if grounded else "plain", time.perf_counter(), time.perf_counter(),
                  threading.current_thread().name))
    return "Gemini answer one. Two.", None


def fake_persist(user_id, role, content, mode, trip_id=None, metadata=None):
    saved.append((role, content))


def wait_background():
    deadline = time.time() + 5     # pool threads stay alive: wait until every running answer gave its slot back
    while tgs._parallel_slots._value < tgs.PARALLEL_ANSWER_SLOTS and time.time() < deadline:
        time.sleep(0.02)
    for t in threading.enumerate():
        if t.name.startswith("voice-history"):
            t.join(2)


def reset(**kw):
    wait_background()
    calls.clear()
    saved.clear()
    state.update({"answer_s": 0.2, "answer": (SECRET, None), "guard_s": 0.1, "guard": (True, "PASSED_TO_LLM", ""),
                  "skip": "grounded:http_429"})
    state.update(kw)


def kinds():
    return [c[0] for c in sorted(calls, key=lambda c: c[1])]


def call(kind):
    return next(c for c in calls if c[0] == kind)


def ask(q="Hawa Mahal kisne banaya tha?", fast=True, lang="hi"):
    t0 = time.perf_counter()
    a = tgs.voice_answer(q, lang, user_id="u_paralleltest", fast=fast)
    return a, time.perf_counter() - t0


buf = io.StringIO()
handler = logging.StreamHandler(buf)
handler.setLevel(logging.DEBUG)
logging.getLogger().addHandler(handler)          # root: every logger propagates here (one copy per record)
for name in ("", tgs.log.name, "voice", "openai_client"):
    logging.getLogger(name).setLevel(logging.DEBUG)

patches = [mock.patch.object(tgs, "_voice_llm_result", fake_llm_result),
           mock.patch.object(tgs, "evaluate_cost_guards", fake_guard),
           mock.patch.object(tgs, "_gemini_rest", fake_gem),
           mock.patch.object(tgs, "persist_message", fake_persist),
           mock.patch.object(tgs, "_gemini_skip_reason", lambda: state["skip"]),
           mock.patch.object(tgs, "_maybe_probe_gemini", lambda: calls.append(("probe", time.perf_counter(), 0, "")))]
for p in patches:
    p.start()

DECLINE = tgs.VOICE_DECLINE["hi"]
try:
    print("== allowed: answer and guard run at the same time")
    reset(answer_s=0.4, guard_s=0.3)
    a, took = ask()
    wait_background()
    g, o = call("guard"), call("openai")
    check("answered by OpenAI, 2 sentences, note, gemini_skip",
          a["status"] == "ok" and a["source"] == "openai" and a["spoken"] == "Zebrasecret answer one. Zebrasecret two."
          and a["note"] == tgs.VOICE_NOTE["hi"] and a["fallback_code"] == "gemini_skip", a)
    check("the answer started before the guard ended (parallel)", o[1] < g[2], (o[1], g[2]))
    check("the answer ran on the dedicated pool", o[3].startswith("lk-answer"), o[3])
    check(f"turn took ~max(guard, answer), not the sum ({took:.2f} s)", took < 0.62, took)
    check("history saved (question + answer) after an allowed turn", [r for r, _ in saved] == ["user", "assistant"], saved)
    check("timings: guard, openai, openai_wait, history", {"guard", "openai", "openai_wait", "history"} <= set(a["timings"]),
          a["timings"])
    check("Gemini never called; probe only after the guard allowed", "grounded" not in kinds() and "plain" not in kinds()
          and call("probe")[1] >= g[2], kinds())

    print("== guard allows slowly (answer long done)")
    reset(answer_s=0.05, guard_s=0.5)
    a, took = ask()
    check("answer used once the guard allowed", a["status"] == "ok" and a["spoken"].startswith("Zebrasecret"), a)
    check(f"turn ~ the guard's time ({took:.2f} s)", 0.5 <= took < 0.7, took)

    print("== emergency (allowed through the essential gate): answered exactly as a travel turn")
    reset(guard=(True, "PASSED_ESSENTIAL_NEED", ""))
    a, _ = ask("Paas mein hospital kahan hai?")
    check("emergency: status ok, OpenAI answer", a["status"] == "ok" and a["spoken"].startswith("Zebrasecret"), a)

    for title, kw in [("guard refuses while the answer is still running", dict(answer_s=0.6, guard_s=0.1,
                                                                             guard=(False, "OFF_TOPIC", "x"))),
                      ("guard refuses after the answer finished", dict(answer_s=0.05, guard_s=0.3,
                                                                       guard=(False, "OFF_TOPIC", "x"))),
                      ("guard times out (unknown, classifier unavailable)", dict(answer_s=0.1, guard_s=0.5,
                                                                                guard=(False, "CLASSIFIER_UNAVAILABLE", "x"))),
                      ("guard says unknown (low confidence)", dict(guard=(False, "LOW_CONFIDENCE", "x"))),
                      ("answer fails + guard refuses", dict(answer=(None, "LLMTransient"), guard=(False, "OFF_TOPIC", "x")))]:
        print("== " + title)
        reset(**kw)
        log_start = len(buf.getvalue())
        a, took = ask("zebraquestion: tell me a joke")
        check("today's exact decline line", a["status"] == "declined" and a["spoken"] == DECLINE, a)
        answer_s, guard_s = kw.get("answer_s", 0.2), kw.get("guard_s", 0.1)
        if answer_s > guard_s:
            check(f"returned without waiting for the answer ({took:.2f} s)", took < guard_s + 0.15, took)
        wait_background()
        time.sleep(kw.get("answer_s", 0.2))
        wait_background()
        logs = buf.getvalue()[log_start:]
        check("no answer text / no answer error in logs", "Zebrasecret" not in logs and "openai failed" not in logs
              and "LLMTransient" not in logs and "zebraquestion" not in logs, logs)
        check("nothing saved to history", saved == [], saved)
        check("no Gemini call, no probe", not {"grounded", "plain", "probe"} & set(kinds()), kinds())
        check("the refusal line logged as today", "cost guard refused" in logs, logs)

    print("== answer fails + guard allows")
    reset(answer=(None, "LLMTransient"))
    log_start = len(buf.getvalue())
    a, _ = ask()
    logs = buf.getvalue()[log_start:]
    check("status failed (the agent says ANSWER_FAILED, as today)", a["status"] == "failed" and a["spoken"] is None, a)
    check("the failure logged once, error class only (as today)", logs.count("openai failed: LLMTransient") == 1, logs)
    check("nothing saved", saved == [], saved)

    print("== pool full -> today's order")
    reset(answer_s=0.2, guard_s=0.2)
    held = [tgs._parallel_slots.acquire(blocking=False) for _ in range(tgs.PARALLEL_ANSWER_SLOTS)]
    try:
        a, took = ask()
    finally:
        for h in held:
            if h:
                tgs._parallel_slots.release()
    g, o = call("guard"), call("openai")
    check("all slots were taken", all(held), held)
    check("answer started only after the guard (sequential)", o[1] >= g[2], (o[1], g[2]))
    check("answer on the turn's own thread", not o[3].startswith("lk-answer"), o[3])
    check("same answer as the parallel path", a["status"] == "ok" and a["spoken"].startswith("Zebrasecret")
          and a["fallback_code"] == "gemini_skip", a)

    print("== Gemini not skipped -> old path (grounded Gemini after the guard, no parallel)")
    reset(skip=None)
    a, _ = ask()
    check("grounded Gemini answered, OpenAI not called", kinds() == ["guard", "grounded"]
          and a["source"] == "gemini_grounded", kinds())

    print("== timings / prices question -> old path (no answer call at all)")
    reset()
    a, _ = ask("Amber Fort ki timing kya hai?")
    check("no_facts, only the guard ran", a["status"] == "no_facts" and kinds() == ["guard", "probe"], (a, kinds()))

    print("== fast=False (/ws/voice, LIVEKIT_FAST=0): never parallel")
    reset()
    a, _ = ask(fast=False)
    check("/ws/voice path: guard then grounded Gemini, no OpenAI, no pool thread", kinds() == ["guard", "grounded"]
          and not any(c[3].startswith("lk-answer") for c in calls), kinds())

    print("== slots")
    wait_background()
    check("every slot released", tgs._parallel_slots._value == tgs.PARALLEL_ANSWER_SLOTS, tgs._parallel_slots._value)
finally:
    for p in patches:
        p.stop()

print(f"\n{'ALL PASS' if not FAILS else f'{len(FAILS)} FAILED: ' + ', '.join(FAILS)}")
sys.exit(1 if FAILS else 0)
