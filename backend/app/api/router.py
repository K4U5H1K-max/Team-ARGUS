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

from app.api.routes import (
    digital_twin,
    spatial,
    risk,
    knowledge,
    response,
    graph,
    analytics,
    replay,
    dashboard,
    intelligence,
)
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
api_v1_router.include_router(digital_twin.router, prefix="/digital-twin", tags=["digital-twin"])
api_v1_router.include_router(spatial.router, prefix="/spatial", tags=["spatial"])
api_v1_router.include_router(risk.router, prefix="/risks", tags=["risks"])
api_v1_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_v1_router.include_router(response.router, prefix="/responses", tags=["responses"])
api_v1_router.include_router(graph.router, prefix="/graph", tags=["graph"])
api_v1_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_v1_router.include_router(replay.router, prefix="/replay", tags=["replay"])
api_v1_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_v1_router.include_router(intelligence.router, prefix="/intelligence", tags=["intelligence"])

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
