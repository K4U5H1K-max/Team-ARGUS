import pytest
from datetime import datetime, UTC
from unittest.mock import AsyncMock

from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.entities.zone import Zone
from app.digital_twin.projections.builder import ProjectionBuilder
from app.digital_twin.projections.models import ZoneProjection


@pytest.fixture
def mock_store():
    store = AsyncMock()
    return store


@pytest.fixture
def builder(mock_store):
    return ProjectionBuilder(mock_store)


@pytest.mark.asyncio
async def test_build_zone_projection(builder, mock_store):
    zone = Zone(id="zone-1", plant_id="plant-1", name="Test Zone", risk_level="low")
    mock_store.get_entity.return_value = zone
    
    sensor = Sensor(id="sensor-1", plant_id="plant-1", zone_id="zone-1", sensor_type="temp")
    
    # Configure mock store to return specific entities when queried by zone
    async def mock_get_entities_by_zone(zone_id, entity_cls):
        if entity_cls == Sensor:
            return [sensor]
        return []
        
    mock_store.get_entities_by_zone = mock_get_entities_by_zone
    
    projection = await builder.build_zone("zone-1")
    
    assert isinstance(projection, ZoneProjection)
    assert projection.id == "zone-1"
    assert projection.risk_level == "low"
    assert len(projection.sensors) == 1
    assert projection.sensors[0].id == "sensor-1"
    assert len(projection.workers) == 0
