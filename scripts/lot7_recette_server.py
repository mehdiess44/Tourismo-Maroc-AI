"""Isolated Lot 7 API harness; failure modes are never enabled in production."""

import argparse
import tempfile
import json
from pathlib import Path

import uvicorn
from fastapi.responses import JSONResponse, Response

from tourismo import api, vision


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18770)
    args = parser.parse_args()
    state = {"mode": "normal"}
    artifacts = vision.ARTIFACTS
    empty = tempfile.TemporaryDirectory(prefix="tourismo-lot7-no-model-")
    events = []

    @api.app.get("/__recipe/events")
    def get_events():
        return events

    @api.app.post("/__recipe/state")
    def set_state(payload: dict):
        mode = payload.get("mode", "normal")
        if mode not in {"normal", "no-api", "no-model", "no-places", "no-catalog", "no-map"}:
            return JSONResponse({"detail": "Unknown test mode"}, status_code=400)
        state["mode"] = mode
        vision.ARTIFACTS = Path(empty.name) if mode == "no-model" else artifacts
        vision.load_model.cache_clear()
        return state

    @api.app.middleware("http")
    async def inject_failure(request, call_next):
        if request.url.path.startswith("/__recipe/"):
            return await call_next(request)
        mode, path = state["mode"], request.url.path
        if mode == "no-api" and (path.startswith("/entities/") or path in {"/recognitions", "/catalog", "/places", "/itineraries", "/map"}):
            return JSONResponse({"detail": "Service de recette temporairement indisponible. Réessayez."}, status_code=503)
        if mode == "no-places" and path == "/places":
            return JSONResponse({})
        if mode == "no-catalog" and path == "/catalog":
            return JSONResponse([])
        if mode == "no-map" and path == "/map":
            return JSONResponse({"detail": "Fond de carte de recette indisponible."}, status_code=503)
        payload = await request.json() if path == "/itineraries" and request.method == "POST" else None
        response = await call_next(request)
        if path in {"/recognitions", "/itineraries"} and request.method == "POST":
            content = b"".join([chunk async for chunk in response.body_iterator])
            events.append({"path": path, "mode": mode, "request": payload,
                           "status": response.status_code, "response": json.loads(content)})
            return Response(content, status_code=response.status_code, headers=dict(response.headers))
        return response

    uvicorn.run(api.app, host="127.0.0.1", port=args.port)
