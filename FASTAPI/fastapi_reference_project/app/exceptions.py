"""Centralized handler for unexpected application exceptions."""
from fastapi import Request
from fastapi.responses import JSONResponse


async def unexpected_error_handler(request: Request, exc: Exception):
    """Return a safe generic 500 response without exposing internal details.

    Detailed exception diagnostics should be logged server-side in a production
    application. The response includes the request ID when middleware assigned one.
    """
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred.",
            "request_id": getattr(request.state, "request_id", None),
        },
    )
