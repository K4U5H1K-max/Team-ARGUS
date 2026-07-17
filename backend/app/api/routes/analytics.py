"""
Analytics & KPI APIs (Phase 7).
"""

from fastapi import APIRouter
from app.analytics.safety_analytics import SafetyAnalyticsEngine
from app.analytics.kpi_engine import KPIEngine

router = APIRouter()
analytics_engine = SafetyAnalyticsEngine()
kpi_engine = KPIEngine()


@router.get("/kpis")
async def get_kpis() -> dict:
    return kpi_engine.get_executive_kpis()


@router.get("/zones/dangerous")
async def get_dangerous_zones() -> list[dict]:
    return analytics_engine.get_most_dangerous_zones()


@router.get("/workers/exposure")
async def get_worker_exposure() -> list[dict]:
    return analytics_engine.get_worker_exposure()
