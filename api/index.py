"""Vercel Python function: serves the SIRIH-BATU FastAPI backend at /api/v1/* (see vercel.json).

The frontend is static on the same domain, so no CORS and no separate API host are needed.
The datasets are loaded here, at import, so the API also works when the runtime skips ASGI lifespan.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.core.datasets import DataNotReady, DatasetRegistry  # noqa: E402
from app.main import create_app  # noqa: E402

app = create_app()

try:
    app.state.registry = DatasetRegistry.load(get_settings().data_dir)
    app.state.registry_error = None
except DataNotReady as e:
    app.state.registry = None
    app.state.registry_error = str(e)
