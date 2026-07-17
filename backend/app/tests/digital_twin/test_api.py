import pytest
from httpx import AsyncClient

from app.dependencies.digital_twin import get_snapshot_service
from app.digital_twin.projections.models import ZoneProjection


@pytest.fixture
def override_snapshot_service(app):
    class MockService:
        async def get_zone_snapshot(self, zone_id):
            if zone_id == "zone-1":
                return ZoneProjection(
                    id="zone-1", updated_at="2026-07-17T00:00:00Z", version=1,
                    plant_id="plant-1", name="Test Zone", risk_level="low"
                )
            return None
            
    app.dependency_overrides[get_snapshot_service] = lambda: MockService()
    yield
    app.dependency_overrides.pop(get_snapshot_service)


@pytest.mark.asyncio
async def test_get_zone_api(async_client: AsyncClient, override_snapshot_service):
    response = await async_client.get("/api/v1/digital-twin/zones/zone-1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "zone-1"
    assert data["name"] == "Test Zone"

@pytest.mark.asyncio
async def test_get_zone_api_not_found(async_client: AsyncClient, override_snapshot_service):
    response = await async_client.get("/api/v1/digital-twin/zones/zone-99")
    assert response.status_code == 404
