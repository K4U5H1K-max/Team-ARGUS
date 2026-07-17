"""
Frontend Aggregation APIs (Phase 7).

High-level endpoints that fuse Graph, Analytics, and KPIs into dashboard-ready payloads.
"""

from fastapi import APIRouter
from app.analytics.kpi_engine import KPIEngine
from app.analytics.safety_analytics import SafetyAnalyticsEngine
from app.observability.monitor import SystemMonitor

router = APIRouter()
kpi_engine = KPIEngine()
analytics_engine = SafetyAnalyticsEngine()
monitor = SystemMonitor()


@router.get("/executive-summary")
async def get_executive_summary() -> dict:
    """Provides the exact payload required for the Executive Dashboard."""
    return {
        "kpis": kpi_engine.get_executive_kpis(),
        "alerts": analytics_engine.get_most_dangerous_zones(),
        "system_health": monitor.get_system_health()
    }
