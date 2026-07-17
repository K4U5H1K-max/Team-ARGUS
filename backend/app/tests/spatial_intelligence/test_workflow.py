import pytest
from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet, EntityChange
from app.spatial_intelligence.workflow.graph import spatial_graph

@pytest.mark.asyncio
async def test_spatial_workflow():
    changeset = DigitalTwinChangeSet(
        changeset_id="cs-1",
        correlation_id="evt-1",
        plant_id="plant-1"
    )
    changeset.add_change(
        entity_id="worker-1",
        entity_type="Worker",
        version=2,
        payload={"longitude": 40.7128, "latitude": -74.0060}
    )
    
    changeset.add_change(
        entity_id="sensor-gas-1",
        entity_type="Sensor",
        version=1,
        payload={"longitude": 40.7130, "latitude": -74.0065, "sensor_type": "gas", "current_value": 15.0}
    )

    initial_state = {
        "changeset": changeset,
        "spatial_updates": {},
        "spatial_removals": {},
        "hazards_detected": [],
        "heatmap_updates": [],
        "status": "init"
    }

    final_state = await spatial_graph.ainvoke(initial_state)

    assert final_state["status"] == "merged"
    assert "worker-1" in final_state["spatial_updates"]
    assert "sensor-gas-1" in final_state["spatial_updates"]
    
    assert len(final_state["hazards_detected"]) == 1
    assert "High gas detected" in final_state["hazards_detected"][0]
    
    assert len(final_state["heatmap_updates"]) == 2
    layers = [u[0] for u in final_state["heatmap_updates"]]
    assert "worker_density" in layers
    assert "gas_concentration" in layers
