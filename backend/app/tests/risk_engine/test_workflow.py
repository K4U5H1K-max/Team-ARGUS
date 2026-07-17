import pytest

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.risk_engine.evidence.graph import ReasoningGraph
from app.risk_engine.workflow.graph import risk_graph
from app.services.risk_bus import RiskBus


@pytest.mark.asyncio
async def test_risk_workflow_explosion():
    # Setup the changeset with high gas and hot work permit
    cs = DigitalTwinChangeSet(changeset_id="cs-1", correlation_id="c-1", plant_id="plant-1")
    
    # Gas Sensor over threshold
    cs.add_change(entity_id="sensor-1", entity_type="Sensor", version=1, 
                  payload={"sensor_type": "gas", "current_value": 20.0})
    
    # Active Hot Work Permit
    cs.add_change(entity_id="permit-1", entity_type="Permit", version=1,
                  payload={"permit_type": "Hot Work", "status": "active"})

    initial_state = {
        "reasoning_graph": ReasoningGraph(changeset=cs),
        "status": "init"
    }

    # Run the deterministic workflow
    final_state = await risk_graph.ainvoke(initial_state)

    graph = final_state["reasoning_graph"]
    
    # Standard reasoners should have extracted 2 evidence points
    assert len(graph.evidence) == 2
    
    # The Explosion risk rule should be triggered
    assert len(graph.triggered_conditions) == 1
    assert graph.triggered_conditions[0].rule_id == "R-EXPLOSION-001"
    
    # Conclusions should be populated (Score, Trace, Recommendation)
    assert len(graph.intermediate_conclusions) == 3
    rec = [c for c in graph.intermediate_conclusions if "RECOMMENDATION" in c]
    assert len(rec) == 1
    assert "Suspend Hot Work" in rec[0]
