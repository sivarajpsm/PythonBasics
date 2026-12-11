"""Application composition root for the FastAPI Reference API.

This module creates the FastAPI application and registers application-wide
behavior such as lifespan handling, middleware, exception handling, and routes.
Run it with: uvicorn app.main:app --reload
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.tasks import router as tasks_router
from app.core.config import APP_TITLE, APP_VERSION
from app.db.session import create_db_tables
from app.exceptions import unexpected_error_handler
from app.middleware import request_context_middleware

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run one-time application startup and shutdown operations.

    The code before `yield` runs during startup. The code after `yield`
    would run during shutdown. Here, startup ensures the SQLite tables exist.
    """
    create_db_tables()
    yield
    # Add shutdown cleanup here if the app later owns long-lived resources.


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="A learning reference demonstrating common FastAPI REST API patterns.",
    lifespan=lifespan,
)

# Middleware wraps request processing so every response gets a request ID.
app.middleware("http")(request_context_middleware)

# Keep unexpected server errors from leaking internal exception details to clients.
app.add_exception_handler(Exception, unexpected_error_handler)

# Register the task endpoints under the prefix declared by the router.
app.include_router(tasks_router)


@app.get("/", tags=["General"])
def root():
    """Return basic API information and links to useful endpoints."""
    return {
        "message": "Welcome to the FastAPI Reference API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["General"])
def health_check():
    """Return a basic process health response.

    This endpoint confirms the application can respond; it does not check
    database connectivity or other downstream dependencies.
    """
    return {"status": "healthy"}
