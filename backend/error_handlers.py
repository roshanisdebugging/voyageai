"""The app's exception handlers. main.py calls install_error_handlers(app, is_allowed_origin) once."""

from typing import Callable, Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

import open_places  # opening hours: swaps may only put in a place open at that slot
from billing import limits
from deps import SWAP_HOURS_DOWN
from trip_area import PlaceOutsideTripArea


def install_error_handlers(app: FastAPI, is_allowed_origin: Callable[[Optional[str]], bool]) -> None:
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        import traceback
        traceback.print_exc()
        # Errors skip the CORS middleware, so add its headers here for allowed sites only.
        # The exception text stays in the server log and is not sent to the client.
        headers = {}
        origin = request.headers.get("origin")
        if is_allowed_origin(origin):
            headers["Access-Control-Allow-Origin"] = origin
            headers["Access-Control-Allow-Credentials"] = "true"
            headers["Vary"] = "Origin"
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error occurred"},
            headers=headers,
        )

    @app.exception_handler(PlaceOutsideTripArea)
    async def place_outside_trip_area_handler(request: Request, exc: PlaceOutsideTripArea):
        return JSONResponse(status_code=422, content={"detail": exc.message, "error_code": exc.code})

    @app.exception_handler(open_places.PlaceClosed)
    async def place_closed_handler(request: Request, exc: open_places.PlaceClosed):
        return JSONResponse(status_code=409, content={"detail": exc.message, "error_code": exc.code, "hours": exc.hours})

    @app.exception_handler(open_places.PlacesUnavailable)
    async def places_unavailable_handler(request: Request, exc: open_places.PlacesUnavailable):
        return JSONResponse(status_code=503, content={"detail": SWAP_HOURS_DOWN, "error_code": "HOURS_UNAVAILABLE"})

    @app.exception_handler(limits.PlanLimitError)
    async def plan_limit_handler(request: Request, exc: limits.PlanLimitError):
        return JSONResponse(status_code=402, content=exc.payload())
