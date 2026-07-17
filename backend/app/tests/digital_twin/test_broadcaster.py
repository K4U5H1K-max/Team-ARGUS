import pytest
from unittest.mock import AsyncMock, patch

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.digital_twin.websocket.broadcaster import WebSocketChangeSetBroadcaster


@pytest.mark.asyncio
@patch("app.digital_twin.websocket.broadcaster.connection_manager")
async def test_broadcast_changeset(mock_conn_mgr):
    # Setup mock manager broadcast
    mock_conn_mgr.broadcast = AsyncMock(return_value=1)
    
    changeset = DigitalTwinChangeSet(
        changeset_id="cs-1",
        correlation_id="evt-1",
        plant_id="plant-1"
    )
    changeset.add_change("zone-1", "Zone", 2, {"risk_level": "high"})
    
    broadcaster = WebSocketChangeSetBroadcaster()
    await broadcaster.process_changeset(changeset)
    
    mock_conn_mgr.broadcast.assert_called_once()
    payload = mock_conn_mgr.broadcast.call_args[0][0]
    
    assert payload["event_type"] == "digital_twin_updated"
    assert "data" in payload
    
    # We parse the json dump back
    import json
    data = json.loads(payload["data"])
    assert data["changeset_id"] == "cs-1"
    assert data["correlation_id"] == "evt-1"
    assert len(data["changes"]) == 1
    assert data["changes"][0]["entity_id"] == "zone-1"
