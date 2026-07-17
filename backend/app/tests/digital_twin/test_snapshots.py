import pytest
from unittest.mock import AsyncMock

from app.digital_twin.projections.models import PlantProjection
from app.digital_twin.snapshots.service import SnapshotService


@pytest.fixture
def mock_store():
    return AsyncMock()


@pytest.fixture
def service(mock_store):
    return SnapshotService(mock_store)


@pytest.mark.asyncio
async def test_get_plant_snapshot(service):
    # Mock the underlying builder call
    service.builder.build_plant = AsyncMock(return_value=PlantProjection(
        id="plant-1", updated_at="2026-07-17T00:00:00Z", version=1,
        name="Main Plant", status="active", total_workers_on_site=50
    ))
    
    plant = await service.get_plant_snapshot("plant-1")
    assert plant is not None
    assert plant.id == "plant-1"
    assert plant.total_workers_on_site == 50
