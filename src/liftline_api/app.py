"""FastAPI app. Thin wrap of the engine. No secrets besides LIFTLINE_DATA_DIR."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from liftline_api.routes import router

DATA_DIR = Path(os.environ.get("LIFTLINE_DATA_DIR", ".demo-data")).resolve()


def create_app() -> FastAPI:
    app = FastAPI(title="Liftline", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "http://127.0.0.1:4173",
            "http://localhost:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.data_dir = DATA_DIR
    app.include_router(router)
    return app


app = create_app()
