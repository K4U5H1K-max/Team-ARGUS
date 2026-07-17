"""
Request logging middleware for the ARGUS backend.

Emits a structured log record for every incoming HTTP request, including:
- A unique ``request_id`` (UUID4) that is injected into structlog's context
  variables so that all log records emitted during request processing share
  the same trace identifier.
- The ``X-Request-ID`` response header so that clients can correlate their
  requests to server-side logs.

The request ID is propagated to the structlog context before invoking the
downstream handler, making it available in all logger calls within route
handlers, services, and repositories without explicit parameter passing.
"""

import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware that assigns and propagates a unique request ID.

    Every HTTP request receives a ``request_id`` UUID that is:
    1. Stored in structlog's context variables (available to all loggers
       within the request lifecycle without explicit forwarding).
    2. Echoed back to the client as the ``X-Request-ID`` response header.
    3. Logged alongside the request method, path, and query string.
    """

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Assign a request ID, bind it to the logging context, and log the request.

        Args:
            request: The incoming HTTP request.
            call_next: The next middleware or route handler in the chain.

        Returns:
            The HTTP response with the ``X-Request-ID`` header set.
        """
        # Honour a client-supplied request ID (useful for distributed tracing)
        # or generate a fresh one if absent.
        request_id: str = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        # Bind the request ID into structlog's async-safe context so that every
        # logger call within this request automatically includes it.
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        logger.info(
            "request_received",
            method=request.method,
            path=request.url.path,
            query=str(request.url.query) or None,
            client_host=request.client.host if request.client else "unknown",
            user_agent=request.headers.get("user-agent", "unknown"),
        )

        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id

        # Clear context vars after the request to prevent leakage between
        # requests in long-lived worker processes.
        structlog.contextvars.clear_contextvars()

        return response
