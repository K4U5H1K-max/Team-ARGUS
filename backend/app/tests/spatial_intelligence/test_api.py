import pytest
from httpx import AsyncClient

from app.dependencies.spatial import get_spatial_store, get_layout_engine
from app.spatial_intelligence.store import RedisSpatialStore
from app.spatial_intelligence.layout import PlantLayoutEngine, PlantLayoutRegion, BoundingBox

@pytest.fixture
def override_spatial_deps(app, mock_redis):
    # Setup mock spatial store
    class MockStore:
        async def get_all_locations(self, plant_id, layer):
            return [{"entity_id": "worker-1", "longitude": 10.0, "latitude": 20.0}]
        
        async def search_radius(self, plant_id, layer, lon, lat, radius, unit):
            return [{"entity_id": "worker-1", "longitude": 10.0, "latitude": 20.0, "distance": 1.5}]

    # Setup mock layout engine
    layout = PlantLayoutEngine("plant-1")
    region = PlantLayoutRegion(
        region_id="zone-1", 
        name="Test Zone", 
        region_type="zone", 
        bounding_box=BoundingBox(min_lon=0.0, min_lat=0.0, max_lon=10.0, max_lat=10.0)
    )
    layout.add_region(region)

    app.dependency_overrides[get_spatial_store] = lambda: MockStore()
    app.dependency_overrides[get_layout_engine] = lambda: layout
    yield
    app.dependency_overrides.pop(get_spatial_store)
    app.dependency_overrides.pop(get_layout_engine)

@pytest.fixture
def mock_redis():
    pass

@pytest.mark.asyncio
async def test_get_plant_map(async_client: AsyncClient, override_spatial_deps):
    response = await async_client.get("/api/v1/spatial/map")
    assert response.status_code == 200
    data = response.json()
    assert data["plant_id"] == "plant-1"
    assert len(data["regions"]) == 1

@pytest.mark.asyncio
async def test_get_zone_spatial(async_client: AsyncClient, override_spatial_deps):
    response = await async_client.get("/api/v1/spatial/zones/zone-1")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Zone"

@pytest.mark.asyncio
async def test_get_proximity(async_client: AsyncClient, override_spatial_deps):
    response = await async_client.get("/api/v1/spatial/proximity?layer=workers&longitude=10.0&latitude=20.0&radius=5")
    assert response.status_code == 200
    assert len(response.json()) == 1

@pytest.mark.asyncio
async def test_get_heatmaps(async_client: AsyncClient, override_spatial_deps):
    response = await async_client.get("/api/v1/spatial/heatmaps?layers=workers&layers=gas")
    assert response.status_code == 200
    data = response.json()
    assert data["plant_id"] == "plant-1"
    # workers layer returned 1 point, gas returned 1 point -> combined heatmap should have 1 point because they snap to same coords in mock
    assert len(data["composite_points"]) == 1
    assert data["composite_points"][0]["intensity"] == 2.0
