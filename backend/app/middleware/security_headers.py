"""
Security headers middleware for the ARGUS backend.

Applies a set of defensive HTTP response headers on every request to mitigate
common web vulnerabilities (XSS, clickjacking, MIME-sniffing, information
disclosure).

Headers applied:
- ``X-Content-Type-Options: nosniff`` — prevents MIME-type sniffing attacks.
- ``X-Frame-Options: DENY`` — prevents the application from being embedded
  in iframes (clickjacking defence).
- ``X-XSS-Protection: 1; mode=block`` — enables the browser's built-in XSS
  filter (legacy support for older browsers).
- ``Referrer-Policy: strict-origin-when-cross-origin`` — limits referrer
  information leakage.
- ``Permissions-Policy`` — disables browser features not required by the API.
- ``Strict-Transport-Security`` — instructs browsers to use HTTPS only
  (applied in production environments only).
- ``Cache-Control: no-store`` — prevents sensitive API responses from being
  cached by proxies or browsers.
- ``X-Powered-By`` header is actively removed to avoid server fingerprinting.
"""

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings

logger = structlog.get_logger(__name__)

# Headers applied to every response unconditionally
_SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": (
        "camera=(), microphone=(), geolocation=(), payment=(), "
        "usb=(), bluetooth=(), accelerometer=(), gyroscope=()"
    ),
    "Cache-Control": "no-store",
}

# HSTS header — only applied in production to avoid breaking local development
_HSTS_HEADER = "max-age=31536000; includeSubDomains; preload"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware that injects defensive security headers into every
    HTTP response.

    This middleware operates at the ASGI level and is applied after all route
    handlers, ensuring security headers are present even on error responses.
    """

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Inject security headers into the response before it is sent to the client.

        Args:
            request: The incoming HTTP request.
            call_next: The next middleware or route handler in the chain.

        Returns:
            The HTTP response with all security headers applied.
        """
        response = await call_next(request)

        # Apply standard security headers
        for header_name, header_value in _SECURITY_HEADERS.items():
            response.headers[header_name] = header_value

        # Apply HSTS only in production (HTTPS required)
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = _HSTS_HEADER

        # Remove server identification headers to reduce attack surface.
        # Starlette's MutableHeaders does not support .pop(); use del with a guard.
        if "X-Powered-By" in response.headers:
            del response.headers["X-Powered-By"]
        if "server" in response.headers:
            del response.headers["server"]

        return response
