import pytest
from datetime import datetime, UTC
from unittest.mock import AsyncMock, patch

from app.digital_twin.entities.zone import Zone
from app.digital_twin.services.digital_twin_service import DigitalTwinService
from app.schemas.events.base import EventSource, IndustrialEvent


@pytest.fixture
def mock_store():
    store = AsyncMock()
    store.get_entity.return_value = None
    return store


@pytest.mark.asyncio
@patch("app.digital_twin.services.digital_twin_service.ChangeSetBus.publish")
async def test_full_ingestion_to_broadcast(mock_publish, mock_store):
    service = DigitalTwinService(mock_store)
    
    event = IndustrialEvent(
        event_id="evt-1",
        source=EventSource.WORKER_LOCATION,
        event_type="location_update",
        plant_id="plant-1",
        zone_id="zone-1",
        timestamp=datetime.now(UTC),
        payload={
            "worker_id": "worker-1"
        }
    )
    
    await service.handle_event(event)
    
    # Store should be updated
    mock_store.save_entity.assert_called_once()
    saved = mock_store.save_entity.call_args[0][0]
    assert saved.id == "worker-1"
    
    # Broadcaster should be called
    mock_publish.assert_called_once()
    changeset = mock_publish.call_args[0][0]
    
    assert changeset.correlation_id == "evt-1"
    assert "zone-1" in changeset.affected_zones
    assert len(changeset.changes) == 1
    assert changeset.changes[0].entity_id == "worker-1"
    assert changeset.changes[0].entity_type == "Worker"
