"""HTTP middleware for request correlation and basic request-duration logging."""
import logging
import time
import uuid

from fastapi import Request

logger = logging.getLogger("fastapi_reference")


async def request_context_middleware(request: Request, call_next):
    """Attach a request ID to each response and log request timing.

    An upstream caller may supply X-Request-ID. Otherwise, this middleware
    generates a UUID so a request can be correlated across application logs.
    """
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id

    started = time.perf_counter()
    response = await call_next(request)  # Continue through the remaining app pipeline.
    elapsed_ms = (time.perf_counter() - started) * 1000

    response.headers["X-Request-ID"] = request_id
    logger.info(
        "%s %s -> %s (%.2f ms) request_id=%s",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
        request_id,
    )
    return response
