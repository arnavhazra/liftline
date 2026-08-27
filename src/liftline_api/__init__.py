"""Thin FastAPI wrapper around the Liftline engine."""

from liftline_api.app import app, create_app

__all__ = ["app", "create_app"]
