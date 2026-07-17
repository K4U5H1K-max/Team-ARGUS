import pytest
from app.intelligence_center.dashboard.investigation_workspace import InvestigationWorkspace
from app.intelligence_center.simulation.simulation_engine import SimulationEngine

@pytest.mark.asyncio
async def test_investigation_workspace_payload():
    workspace = InvestigationWorkspace()
    payload = workspace.get_workspace_payload("risk-777")
    
    assert payload["investigation_id"] == "INV-risk-777"
    assert "summary" in payload
    assert "ai_metrics" in payload["summary"]
    assert "evidence" in payload
    assert len(payload["evidence"]) > 0
    assert payload["evidence"][0]["correlation_id"] == "corr-risk-777"


@pytest.mark.asyncio
async def test_simulation_engine():
    simulator = SimulationEngine()
    result = simulator.simulate_what_if("inc-404", {"alarm_delay_mins": 2})
    
    assert result["incident_id"] == "inc-404"
    assert "simulated_outcome" in result
    assert result["simulated_outcome"]["new_risk_peak"] == 98
