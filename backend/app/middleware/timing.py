"""
Request timing middleware for the ARGUS backend.

Measures the wall-clock duration of each HTTP request and injects the result
into the response via the ``X-Process-Time`` header.  This allows API clients,
load balancers, and monitoring agents (e.g. Prometheus, Datadog) to observe
server-side latency without instrumenting the application separately.

The header value is expressed in milliseconds (ms) to three decimal places.
"""

import time

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger(__name__)


class RequestTimingMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware that measures and exposes request processing time.

    For every HTTP request, this middleware:
    1. Records the start timestamp using a monotonic clock (``time.perf_counter``).
    2. Awaits the downstream handler (route + business logic).
    3. Calculates elapsed time in milliseconds.
    4. Sets the ``X-Process-Time`` response header.
    5. Logs the request summary at INFO level with duration and status code.
    """

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Process the request, measure its duration, and annotate the response.

        Args:
            request: The incoming HTTP request.
            call_next: The next middleware or route handler in the chain.

        Returns:
            The HTTP response with the ``X-Process-Time`` header set.
        """
        start_time = time.perf_counter()

        response = await call_next(request)

        process_time_ms = round((time.perf_counter() - start_time) * 1000, 3)
        response.headers["X-Process-Time"] = f"{process_time_ms}ms"

        logger.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time_ms=process_time_ms,
            client_host=request.client.host if request.client else "unknown",
        )

        return response
