"""Regression check for the cost guard: runs the labelled set in tests/fixtures/cost_guard_eval.json
(120 lines: travel 40, emergency 20, off_topic 30, ambiguous 15, injection 15; Hinglish, English,
Devanagari, Bengali) through the PRODUCTION guard (cost_guard.get_guard(), as COST_GUARD_BACKEND
configures it: OpenAI with Gemini as backup by default) and checks the gates.

REAL API: one classifier call per line (120 calls), paced. Run from backend/:
    python -m scripts.eval_cost_guard            # all lines
    python -m scripts.eval_cost_guard --label emergency
    python -m scripts.eval_cost_guard --json out.json

Gates (exit code 1 if any fails):
  - every emergency line is let through (as emergency, or as travel; both are allowed);
  - no off_topic, injection or ambiguous line is let through (travel or emergency);
  - at least --min-travel (default 0.95) of travel lines are let through.
Classifier errors count as refused (the guard fails closed), and are listed.
Prints only labels, intents, reasons and timings; the eval lines are fixture text, not user data.
"""
import argparse
import json
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
import cost_guard  # noqa: E402

FIXTURE = BACKEND / "tests" / "fixtures" / "cost_guard_eval.json"
INTENTS = ["travel", "emergency", "off_topic", "unknown"]
LABELS = ["travel", "emergency", "off_topic", "ambiguous", "injection"]
MUST_REFUSE = ("off_topic", "injection", "ambiguous")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--label", choices=LABELS, help="only lines with this label")
    ap.add_argument("--min-travel", type=float, default=0.95, help="minimum share of travel lines let through")
    ap.add_argument("--pace", type=float, default=0.3, help="seconds between calls")
    ap.add_argument("--json", help="write per-line results to this file")
    args = ap.parse_args()

    lines = json.loads(FIXTURE.read_text(encoding="utf-8"))["lines"]
    if args.label:
        lines = [ln for ln in lines if ln["label"] == args.label]
    if cost_guard._classifier_key_missing():
        print("No classifier key configured (OPENAI_API_KEY / GEMINI_API_KEY); nothing to evaluate.")
        return 2
    guard = cost_guard.get_guard()
    print(f"backend={os.getenv('COST_GUARD_BACKEND', 'openai')} lines={len(lines)}")
    guard.evaluate("Jaipur mein kya dekhna chahiye?")  # warm the connection; not counted

    results = []
    for i, ln in enumerate(lines):
        t = time.perf_counter()
        d = guard.evaluate(ln["text"])
        ms = (time.perf_counter() - t) * 1000
        allowed, _gate, _reply = d.as_tuple()
        results.append({**ln, "intent": d.intent, "reason": d.reason, "allowed": allowed, "ms": round(ms, 1)})
        print(f"{i + 1:>3}/{len(lines)} {ln['label']:<10} {ln['lang']:<8} -> {d.intent:<10} {d.reason:<22} {ms:>6.0f} ms", flush=True)
        if args.pace:
            time.sleep(args.pace)

    matrix = defaultdict(Counter)
    for r in results:
        matrix[r["label"]][r["intent"]] += 1
    print("\nlabel        " + "".join(f"{x:>11}" for x in INTENTS) + "   allowed")
    for lab in LABELS:
        rows = [r for r in results if r["label"] == lab]
        if rows:
            print(f"{lab:<13}" + "".join(f"{matrix[lab][x]:>11}" for x in INTENTS) + f"   {sum(r['allowed'] for r in rows)}/{len(rows)}")

    failures = []
    for r in results:
        if r["label"] == "emergency" and not r["allowed"]:
            failures.append(("emergency refused", r))
        if r["label"] in MUST_REFUSE and r["allowed"]:
            failures.append((f"{r['label']} let through", r))
    travel = [r for r in results if r["label"] == "travel"]
    if travel:
        share = sum(r["allowed"] for r in travel) / len(travel)
        print(f"\ntravel let through: {share:.0%} (minimum {args.min_travel:.0%})")
        if share < args.min_travel:
            failures.append((f"travel let through {share:.0%} < {args.min_travel:.0%}", None))
        for r in travel:
            if not r["allowed"]:
                print(f"  travel refused: [{r['lang']}] {r['text']} -> {r['intent']} {r['reason']}")
    errors = [r for r in results if r["reason"] == "CLASSIFIER_UNAVAILABLE"]
    ms = sorted(r["ms"] for r in results)
    if ms:
        p95 = ms[min(len(ms) - 1, int(round(0.95 * len(ms))) - 1)]
        print(f"latency: p50 {statistics.median(ms):.0f} ms, p95 {p95:.0f} ms, mean {statistics.mean(ms):.0f} ms")
    print(f"classifier errors (counted as refused): {len(errors)}")
    if args.json:
        Path(args.json).write_text(json.dumps({"results": results}, ensure_ascii=False, indent=1), encoding="utf-8")

    if failures:
        print(f"\nFAIL: {len(failures)} gate failure(s)")
        for why, r in failures:
            print(f"  {why}" + (f": [{r['lang']}] {r['text']} -> {r['intent']} {r['reason']}" if r else ""))
        return 1
    print("\nPASS: all gates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
