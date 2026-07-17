"""
CORS middleware configuration for the ARGUS backend.

Configures FastAPI's built-in ``CORSMiddleware`` using the ``CORS_*``
settings from ``app.core.config``.

Security considerations:
- In production, ``CORS_ALLOWED_ORIGINS`` should be set to the exact set of
  frontend origins that are permitted to make cross-origin requests.
- Wildcard (``"*"``) origins must NOT be used alongside
  ``CORS_ALLOW_CREDENTIALS = True`` — the browser will reject such responses.
- The configuration here is intentionally permissive in development and
  should be tightened via environment variables before deploying.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings


def register_cors_middleware(app: FastAPI) -> None:
    """
    Attach CORS middleware to the FastAPI application instance.

    This function must be called during application factory setup, before
    any routes are registered.

    Args:
        app: The FastAPI application instance.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOWED_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOWED_METHODS,
        allow_headers=settings.CORS_ALLOWED_HEADERS,
        # Expose these headers to the browser — useful for pagination and
        # rate limiting information in API responses.
        expose_headers=[
            "X-Request-ID",
            "X-Process-Time",
            "X-Total-Count",
            "X-Page",
            "X-Page-Size",
        ],
    )
