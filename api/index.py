"""Vercel Python function: serves the SIRIH-BATU FastAPI backend at /api/v1/* (see vercel.json).

The frontend is static on the same domain, so no CORS and no separate API host are needed.
The datasets are loaded here, at import, so the API also works when the runtime skips ASGI lifespan.
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

try:
    from app.core.config import get_settings
    from app.core.datasets import DataNotReady, DatasetRegistry
    from app.main import create_app

    app = create_app()
    try:
        app.state.registry = DatasetRegistry.load(get_settings().data_dir)
        app.state.registry_error = None
    except DataNotReady as e:
        app.state.registry = None
        app.state.registry_error = str(e)
except Exception:  # TEMP diagnostics: show the startup error instead of a bare FUNCTION_INVOCATION_FAILED
    _detail = {
        "status": "STARTUP_FAILED",
        "error": traceback.format_exc()[-3000:],
        "python": sys.version,
        "root": str(ROOT),
        "root_listing": sorted(p.name for p in ROOT.iterdir()) if ROOT.exists() else None,
        "data_listing": sorted(p.name for p in (ROOT / "data").glob("*/*"))[:40] if (ROOT / "data").exists() else None,
    }
    _body = json.dumps(_detail, indent=1).encode()

    async def app(scope, receive, send):  # minimal ASGI app, no imports needed
        if scope["type"] == "lifespan":
            while True:
                msg = await receive()
                if msg["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif msg["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        await send({"type": "http.response.start", "status": 500,
                    "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": _body})
