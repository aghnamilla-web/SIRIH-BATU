"""Vercel Python function: serves the SIRIH-BATU FastAPI backend at /api/v1/* (see vercel.json).

The frontend is static on the same domain, so no CORS and no separate API host are needed.
The datasets are loaded here, at import, so the API also works when the runtime skips ASGI lifespan.
"""
from __future__ import annotations

import ctypes
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

# The rasterio wheels link against the system libexpat.so.1, which the Vercel Python runtime lacks.
# api/lib/libexpat.so.1 comes from Debian 11 (libexpat1 2.2.10-2+deb11u5, MIT, needs glibc >= 2.25).
# Loading it first, with RTLD_GLOBAL, lets the dynamic loader resolve rasterio's dependency.
if sys.platform.startswith("linux"):
    ctypes.CDLL(str(Path(__file__).with_name("lib") / "libexpat.so.1"), mode=ctypes.RTLD_GLOBAL)


def _build_app():
    from app.core.config import get_settings
    from app.core.datasets import DataNotReady, DatasetRegistry
    from app.main import create_app

    api = create_app()
    try:
        api.state.registry = DatasetRegistry.load(get_settings().data_dir)
        api.state.registry_error = None
    except DataNotReady as e:
        api.state.registry = None
        api.state.registry_error = str(e)
    return api


def _startup_failed_app(detail: str):
    """A bare ASGI app that answers every request with the startup error (shows up in /api/v1/health)."""
    body = json.dumps({"status": "STARTUP_FAILED", "error": detail[-3000:]}, indent=1).encode()

    async def failed(scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                msg = await receive()
                if msg["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif msg["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        await send({"type": "http.response.start", "status": 500, "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": body})

    return failed


try:
    _app = _build_app()
except Exception:
    _app = _startup_failed_app(traceback.format_exc())

app = _app
