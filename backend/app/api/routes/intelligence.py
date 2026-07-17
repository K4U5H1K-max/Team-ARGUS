"""
Intelligence Center APIs (Phase 7.5).

Exposes all explanation, traversal, and aggregation endpoints.
"""

from fastapi import APIRouter
from app.intelligence_center.dashboard.investigation_workspace import InvestigationWorkspace
from app.intelligence_center.heatmaps.heatmap_explainer import HeatmapExplainer
from app.intelligence_center.simulation.simulation_engine import SimulationEngine
from app.intelligence_center.export.export_engine import ExportEngine

router = APIRouter()

workspace = InvestigationWorkspace()
heatmap_explainer = HeatmapExplainer()
simulator = SimulationEngine()
exporter = ExportEngine()


@router.get("/investigation/{risk_id}")
async def get_investigation_workspace(risk_id: str) -> dict:
    """The massive pre-aggregated payload for the investigation UI."""
    return workspace.get_workspace_payload(risk_id)


@router.get("/heatmap/explain/{cell_id}")
async def explain_heatmap_cell(cell_id: str) -> dict:
    """Deconstructs a cell's risk into specific components."""
    return heatmap_explainer.explain_cell(cell_id)


@router.post("/simulation/{incident_id}")
async def simulate_scenario(incident_id: str, alterations: dict) -> dict:
    """Runs a what-if simulation by altering deterministic inputs."""
    return simulator.simulate_what_if(incident_id, alterations)


@router.get("/export/{risk_id}/pdf")
async def export_investigation(risk_id: str) -> dict:
    """Generates a compliance-ready PDF report."""
    return exporter.generate_incident_report(risk_id)
