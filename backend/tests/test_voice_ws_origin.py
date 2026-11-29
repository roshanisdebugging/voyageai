"""
/ws/voice origin rule: a listed origin, or the same address the socket was opened on (Origin host == Host,
e.g. the Docker build behind an ngrok tunnel), is accepted; any other site is refused with 4403.

No database, Redis or AI: login is patched to fail, so an ACCEPTED socket ends with 4401 and a REFUSED one
with 4403 before accept.

    python -m tests.test_voice_ws_origin
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("VOICE_DEBUG_STORE", "false")

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

from voice import ws as voice_ws  # noqa: E402

failures = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        failures.append(name)


# ---- pure rule
same = voice_ws.is_same_origin
check("ngrok https origin == host", same("https://ab12.ngrok-free.app", "ab12.ngrok-free.app"))
check("default https port ignored", same("https://ab12.ngrok-free.app", "ab12.ngrok-free.app:443"))
check("localhost with port", same("http://localhost:8080", "localhost:8080"))
check("case-insensitive", same("https://AB12.ngrok-free.app", "ab12.NGROK-free.app"))
check("other site refused", not same("https://evil.example", "ab12.ngrok-free.app"))
check("port mismatch refused", not same("http://localhost:9999", "localhost:8080"))
check("lookalike suffix refused", not same("https://ab12.ngrok-free.app.evil.example", "ab12.ngrok-free.app"))
check("null origin refused", not same("null", "ab12.ngrok-free.app"))
check("missing host refused", not same("https://ab12.ngrok-free.app", None))
check("non-http scheme refused", not same("file://ab12.ngrok-free.app", "ab12.ngrok-free.app"))


# ---- the real handshake
async def _no_login(_websocket):
    return None


voice_ws._authenticate = _no_login
app = FastAPI()
voice_ws.mount_voice(app, origin_allowed=lambda o: o == "http://localhost:5173")


def close_code(origin, host):
    headers = {"host": host}
    if origin:
        headers["origin"] = origin
    with TestClient(app, base_url=f"http://{host}") as client:
        try:
            with client.websocket_connect("/ws/voice", headers=headers) as sock:
                while True:
                    sock.receive_text()
        except WebSocketDisconnect as exc:
            return exc.code


check("ngrok same-origin accepted (4401, not 4403)", close_code("https://ab12.ngrok-free.app", "ab12.ngrok-free.app") == 4401)
check("listed origin accepted", close_code("http://localhost:5173", "localhost:80") == 4401)
check("foreign origin refused 4403", close_code("https://evil.example", "ab12.ngrok-free.app") == 4403)
check("no Origin (non-browser) accepted", close_code(None, "localhost:80") == 4401)

print()
print("ALL PASS" if not failures else f"{len(failures)} FAILED: {failures}")
sys.exit(1 if failures else 0)
