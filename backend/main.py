"""The VoyageAI API: app, middleware, CORS, startup and the routers. Handlers live in routers/, shared dependencies in
deps.py, exception handlers in error_handlers.py."""

import asyncio
import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from starlette.concurrency import run_in_threadpool

from database import get_db, init_db
# Every ORM model must be imported before init_db() creates the tables
import models_db  # noqa: F401
import models_trip  # noqa: F401
import models_itinerary  # noqa: F401
import models_package  # noqa: F401
import models_chat  # noqa: F401
import swap_routes
from billing.routes import build_billing_router, build_webhook_router
from deps import general_limiter, get_current_user
from error_handlers import install_error_handlers
from events_listener import start_redis_events_listener
from livekit_voice.brain_route import router as livekit_brain_router
from livekit_voice.token_route import build_token_router
from redis_client import redis_conn
from routers.admin import build_admin_router
from routers.ai import build_ai_router
from routers.auth import build_auth_router
from routers.budget import build_budget_router
from routers.places import build_places_router
from routers.tour_guide import build_tour_guide_router
from routers.trip_days import build_trip_days_router
from routers.trip_export import build_trip_export_router
from routers.trips import build_trips_router
from routers.tts import build_tts_router
from routers.user import build_user_router
from routers.voice_text import build_voice_text_router
from routers.ws_app import build_ws_app_router, broadcast_trip_update_to_clients
from voice import debug_store as voice_debug_store

# Ensure database tables and indexes are created safely
try:
    init_db()
except Exception as e:
    print(f"[DATABASE] Table creation notice: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Flush stale mock spotlight caches on startup
    from redis_client import redis_conn
    if redis_conn:
        try:
            count = 0
            for key in redis_conn.scan_iter("cache:spotlight:*"):
                redis_conn.delete(key)
                count += 1
            print(f">>> [CLEANUP] Deleted {count} stale spotlight cache keys from Redis.", flush=True)
        except Exception as e:
            print(f"⚠️ [REDIS CLEANUP WARN] {e}", flush=True)

    # Checked plans (pilgrimage cards): one log line per card or rejected file
    import pilgrimage
    pilgrimage.init_cards()

    # Which Google key is in use (name + fingerprint only) and which of its APIs are paused
    from services.google_maps_service import status_line
    print(await run_in_threadpool(status_line), flush=True)

    # STARTUP: Launch Pub/Sub listener as a concurrent background task
    listener_task = asyncio.create_task(
        start_redis_events_listener(broadcast_trip_update_to_clients)
    )
    yield
    # SHUTDOWN: Cancel task cleanly when server stops
    listener_task.cancel()
    try:
        await listener_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="VoyageAI Auth, Preferences & Trip API", version="1.0.0", lifespan=lifespan)

# Prometheus metrics (no secrets required). Exposes /metrics in Prometheus text format.
Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)

# CORS: only these sites may call the API with the user's login cookie.
# Add more with the comma-separated ALLOWED_ORIGINS env var.
_DEFAULT_ALLOWED_ORIGINS = [
    "https://tour-guide-v1.netlify.app",
    "http://localhost",
    "http://localhost:80",
    "http://127.0.0.1",
    "http://127.0.0.1:80",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://localhost:5248",
    "http://127.0.0.1:5248",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
ALLOWED_ORIGINS = list(dict.fromkeys(
    _DEFAULT_ALLOWED_ORIGINS
    + [o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
    # PUBLIC_URL: the address people open (Docker: http://localhost:8080, or the live domain)
    + [u.strip().rstrip("/") for u in [os.getenv("PUBLIC_URL", "")] if u.strip()]
))


def is_allowed_origin(origin: Optional[str]) -> bool:
    return bool(origin) and origin.rstrip("/") in ALLOWED_ORIGINS


# The test-only voice debug store: creates its local tables and says it is ON (nothing unless VOICE_DEBUG_STORE=true).
voice_debug_store.init()

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVER_PORT = os.environ.get("PORT")

@app.middleware("http")
async def add_server_identity_header(request: Request, call_next):
    response = await call_next(request)
    server_info = request.scope.get("server") if hasattr(request, "scope") and request.scope else None
    port = SERVER_PORT or (server_info[1] if server_info and len(server_info) > 1 else "8000")
    response.headers["X-Backend-Node"] = f"node-{port}"
    return response


install_error_handlers(app, is_allowed_origin)

# LiveKit voice: POST /api/voice/token and GET /api/voice/engine.
app.include_router(build_token_router(get_current_user))
# LiveKit: /internal/voice/* for the agent worker only (secret header; blocked at the proxies).
app.include_router(livekit_brain_router)
# Typed voice turns, for when the live mic can't be used: /api/voice/text/*.
app.include_router(build_voice_text_router(get_current_user))

# Paid plans (Razorpay Subscriptions): /api/billing/* and POST /api/webhooks/razorpay.
app.include_router(build_billing_router(get_current_user))
app.include_router(build_webhook_router())

# Order matters where paths overlap: trip_days has the fixed /api/trips/itinerary/... paths and places has the
# highlights, so both come before the routers with /api/trips/{trip_id}/...
app.include_router(build_auth_router(get_current_user))
app.include_router(build_user_router(get_current_user))
app.include_router(build_admin_router(get_current_user))
app.include_router(build_places_router(get_current_user))
app.include_router(build_tts_router(get_current_user))
app.include_router(build_tour_guide_router(get_current_user))
app.include_router(build_ai_router(get_current_user))
app.include_router(build_trip_days_router(get_current_user))
app.include_router(build_trip_export_router(get_current_user))
app.include_router(build_budget_router(get_current_user))
app.include_router(build_trips_router(get_current_user))
app.include_router(build_ws_app_router(get_current_user))

# Itinerary alternatives / swap / undo
app.include_router(swap_routes.build_router(get_current_user, get_db, general_limiter, lambda: redis_conn))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, access_log=True)
