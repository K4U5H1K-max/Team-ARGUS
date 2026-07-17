"""
API v1 router aggregator for the ARGUS backend.

This module assembles the versioned API router by including all route
sub-routers under the ``/api/v1`` prefix.  New feature routers are added
here as they are implemented in future phases.

The WebSocket router is NOT included here — it is attached directly to the
FastAPI application in ``main.py`` without a versioned prefix because
WebSocket handshake paths are typically fixed and not versioned.

Phase 1 additions:
- ``/api/v1/events`` — Event ingestion and query endpoints
"""

from fastapi import APIRouter

from app.api.routes.health import router as health_router

# ---------------------------------------------------------------------------
# Versioned API v1 router
# ---------------------------------------------------------------------------
api_v1_router = APIRouter(prefix="/api/v1")

# Health checks under /api/v1/health (mirrors the root /health endpoints
# but within the versioned namespace for programmatic API clients)
api_v1_router.include_router(health_router)

# ---------------------------------------------------------------------------
# Phase 1 — Event Ingestion Layer
# ---------------------------------------------------------------------------
from app.api.routes.events import router as events_router

api_v1_router.include_router(events_router, prefix="/events")

# ---------------------------------------------------------------------------
# Phase 2+ routers — add here as implemented
# ---------------------------------------------------------------------------
# from app.api.routes.auth import router as auth_router
# api_v1_router.include_router(auth_router, prefix="/auth")

# from app.api.routes.alerts import router as alerts_router
# api_v1_router.include_router(alerts_router, prefix="/alerts")

# from app.api.routes.assets import router as assets_router
# api_v1_router.include_router(assets_router, prefix="/assets")

# from app.api.routes.permits import router as permits_router
# api_v1_router.include_router(permits_router, prefix="/permits")

# from app.api.routes.zones import router as zones_router
# api_v1_router.include_router(zones_router, prefix="/zones")
