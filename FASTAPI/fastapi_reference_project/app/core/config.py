"""Centralized application configuration for the learning project."""
from pathlib import Path

# Resolve the project root from this file so the SQLite file path is predictable.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_URL = f"sqlite:///{PROJECT_ROOT / 'fastapi_reference.db'}"
APP_TITLE = "FastAPI Reference API"
APP_VERSION = "1.0.0"
