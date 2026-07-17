from datetime import datetime, UTC
from unittest.mock import AsyncMock, patch

import pytest

from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.services.digital_twin_service import DigitalTwinService
from app.schemas.events.base import EventSource, IndustrialEvent


@pytest.fixture
def mock_store():
    store = AsyncMock()
    # By default, get_entity returns None so managers will create a new entity
    store.get_entity.return_value = None
    return store


@pytest.fixture
def service(mock_store):
    return DigitalTwinService(mock_store)


@pytest.mark.asyncio
async def test_handle_sensor_reading(service, mock_store):
    event = IndustrialEvent(
        event_id="test-123",
        source=EventSource.IOT_SENSOR,
        event_type="temperature_reading",
        plant_id="plant-1",
        zone_id="zone-1",
        timestamp=datetime.now(UTC),
        payload={
            "device_id": "sensor-1",
            "sensor_type": "temperature",
            "value": 45.0,
            "unit": "C"
        }
    )
    
    await service.handle_event(event)
    
    # Verify save_entity was called with a Sensor object containing the updated values
    mock_store.save_entity.assert_called_once()
    saved_entity = mock_store.save_entity.call_args[0][0]
    
    assert isinstance(saved_entity, Sensor)
    assert saved_entity.id == "sensor-1"
    assert saved_entity.current_value == 45.0
    assert saved_entity.status == "online"
    assert saved_entity.version == 2 # 1 (init) + 1 (update)
