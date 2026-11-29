"""
Docker startup step for the backend container (docker-compose.yml), run before uvicorn:
  1. demo guard: DEMO_MODE=true on an external database (e.g. Neon) -> exit 1, nothing touched
  2. init_db(): creates the tables (idempotent)
  3. DEMO_MODE=true: seeds the demo account + sample trip once (idempotent)
  4. prints which API keys are not set (names only, never a value)
Usage: python -m scripts.docker_start
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import demo  # noqa: E402


def main() -> int:
    try:
        demo.check_guard()
    except demo.DemoGuardError as err:
        print(f"[DEMO] {err}", flush=True)
        return 1
    import database
    database.init_db()
    if demo.demo_mode():
        with database.SessionLocal() as db:
            print(f"[DEMO] demo account {demo.seed(db)} ({demo.demo_email()})", flush=True)
    else:
        print("[DEMO] DEMO_MODE is off: normal login", flush=True)
    print(demo.key_status_line(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
