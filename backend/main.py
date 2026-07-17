"""
ARGUS Backend — Application Entry Point.

This module defines the FastAPI application factory and the ``lifespan``
context manager that governs startup and shutdown behaviour.

Architecture:
- ``create_application()`` constructs and configures the FastAPI instance.
  It is called once at module load time and the result is assigned to ``app``.
- The ``lifespan`` async context manager handles ordered startup (database
  init → Redis connect → middleware → routes) and ordered shutdown
  (Redis disconnect → database close).
- Uvicorn imports ``app`` from this module when running the server.

Run locally (without Docker)::

    cd backend
    uv run uvicorn main:app --reload --port 8000

Run via Docker Compose::

    docker compose up --build
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.router import api_v1_router
from app.api.websocket.handler import router as websocket_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.database.init_models import create_all_tables
from app.database.session import close_db, init_db
from app.middleware.cors import register_cors_middleware
from app.middleware.exception_handlers import register_exception_handlers
from app.middleware.logging import RequestLoggingMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.timing import RequestTimingMiddleware
from app.services.registry_setup import setup_event_registries
from app.utils.redis_client import redis_client

# ---------------------------------------------------------------------------
# Initialise logging before any other module uses a logger.
# This must be the FIRST call in the module.
# ---------------------------------------------------------------------------
configure_logging()

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    FastAPI lifespan context manager governing application startup and shutdown.

    Startup sequence (order matters — later steps depend on earlier ones):
    1. Log startup banner.
    2. Initialise the PostgreSQL async engine and verify connectivity.
    3. Connect to Redis and verify connectivity.

    Shutdown sequence (reverse order):
    1. Disconnect from Redis, draining the connection pool.
    2. Dispose the PostgreSQL engine, closing all pooled connections.

    Raises:
        Exception: Any startup failure is logged and re-raised, preventing
                   the application from entering the serving phase.
    """
    # -------------------------------------------------------------------------
    # STARTUP
    # -------------------------------------------------------------------------
    logger.info(
        "argus_starting",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
        host=settings.HOST,
        port=settings.PORT,
    )

    try:
        await init_db()
        logger.info("startup_database_ready")
    except Exception as exc:
        logger.critical(
            "startup_database_failed",
            error=str(exc),
            exc_info=True,
        )
        raise

    try:
        await create_all_tables()
        logger.info("startup_schema_ready")
    except Exception as exc:
        logger.critical(
            "startup_schema_failed",
            error=str(exc),
            exc_info=True,
        )
        raise

    try:
        await redis_client.connect()
        logger.info("startup_redis_ready")
    except Exception as exc:
        logger.critical(
            "startup_redis_failed",
            error=str(exc),
            exc_info=True,
        )
        raise

    # Phase 1: Bootstrap event source registries
    setup_event_registries()
    logger.info("startup_event_registries_ready")

    logger.info(
        "argus_ready",
        docs_url=f"http://{settings.HOST}:{settings.PORT}/docs",
        health_url=f"http://{settings.HOST}:{settings.PORT}/health",
        ws_url=f"ws://{settings.HOST}:{settings.PORT}/ws",
    )

    # -------------------------------------------------------------------------
    # Yield control to the application — serves traffic between here and the
    # finally block below.
    # -------------------------------------------------------------------------
    yield

    # -------------------------------------------------------------------------
    # SHUTDOWN
    # -------------------------------------------------------------------------
    logger.info("argus_shutting_down")

    await redis_client.disconnect()
    logger.info("shutdown_redis_closed")

    await close_db()
    logger.info("shutdown_database_closed")

    logger.info("argus_stopped")


def create_application() -> FastAPI:
    """
    Application factory — construct, configure, and return the FastAPI instance.

    Separating construction from module-level instantiation makes the
    application trivially testable (tests can call ``create_application()``
    with a patched settings object) and supports future multi-app patterns.

    Returns:
        A fully configured ``FastAPI`` application instance.
    """
    application = FastAPI(
        title=settings.APP_NAME,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        lifespan=lifespan,
        # Disable docs in production to reduce attack surface.
        # Override ENVIRONMENT=development locally to re-enable.
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        # OpenAPI metadata
        contact={
            "name": "Team ARGUS",
        },
        license_info={
            "name": "Proprietary",
        },
        openapi_tags=[
            {
                "name": "Health",
                "description": "Infrastructure health and system metrics endpoints.",
            },
            {
                "name": "Events",
                "description": (
                    "Industrial event ingestion endpoints. Accepts events from IoT sensors, "
                    "SCADA systems, permit-to-work logs, maintenance records, shift logs, "
                    "worker location services, and CCTV analytics."
                ),
            },
            {
                "name": "WebSocket",
                "description": "Real-time bidirectional event stream.",
            },
        ],
    )

    # -------------------------------------------------------------------------
    # Exception handlers — must be registered before middleware
    # -------------------------------------------------------------------------
    register_exception_handlers(application)

    # -------------------------------------------------------------------------
    # Middleware — registered in reverse order of execution.
    # Starlette executes middleware in LIFO (last-in, first-executed) order.
    # Desired execution order (outermost → innermost):
    #   SecurityHeaders → RequestLogging → RequestTiming → CORSMiddleware
    # Therefore registration order is reversed:
    # -------------------------------------------------------------------------
    register_cors_middleware(application)
    application.add_middleware(RequestTimingMiddleware)
    application.add_middleware(RequestLoggingMiddleware)
    application.add_middleware(SecurityHeadersMiddleware)

    # -------------------------------------------------------------------------
    # Routers
    # -------------------------------------------------------------------------

    # Root-level health endpoints (no version prefix — for load balancers)
    from app.api.routes.health import router as health_router
    application.include_router(health_router)

    # Versioned REST API
    application.include_router(api_v1_router)

    # WebSocket endpoint (not versioned — stable path for clients)
    application.include_router(websocket_router)

    # -------------------------------------------------------------------------
    # Root endpoint — minimal identification response
    # -------------------------------------------------------------------------
    @application.get(
        "/",
        include_in_schema=False,
        response_class=JSONResponse,
    )
    async def root() -> dict[str, str]:
        """Application root — returns version and environment information."""
        return {
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT.value,
            "status": "operational",
            "docs": "/docs",
            "health": "/health",
        }

    return application


# ---------------------------------------------------------------------------
# Module-level application instance — Uvicorn imports this.
# ---------------------------------------------------------------------------
app: FastAPI = create_application()
