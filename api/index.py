"""Vercel Python entry: FastAPI app from src/."""

from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from liftline_api.app import app  # noqa: E402,F401
