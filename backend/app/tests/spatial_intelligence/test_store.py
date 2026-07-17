import pytest
import pytest_asyncio
from redis.asyncio import Redis

from app.core.config import settings
from app.spatial_intelligence.store import RedisSpatialStore

@pytest_asyncio.fixture
async def redis():
    r = Redis.from_url(settings.redis_url)
    yield r
    # Cleanup spatial keys
    keys = await r.keys("spatial:test-plant:*")
    if keys:
        await r.delete(*keys)
    await r.aclose()


@pytest.mark.asyncio
async def test_spatial_store_crud(redis):
    store = RedisSpatialStore(redis)
    
    # Add locations
    await store.update_location("test-plant", "workers", "worker-1", 40.7128, -74.0060)
    await store.update_location("test-plant", "workers", "worker-2", 40.7130, -74.0065)
    
    # Get location
    pos = await store.get_location("test-plant", "workers", "worker-1")
    assert pos is not None
    assert abs(pos[0] - 40.7128) < 0.001
    
    # Radius search
    # worker-2 is very close to worker-1
    results = await store.search_radius("test-plant", "workers", 40.7128, -74.0060, radius=500, unit="m")
    assert len(results) == 2
    ids = [r["entity_id"] for r in results]
    assert "worker-1" in ids
    assert "worker-2" in ids
    
    # Get all locations
    all_locs = await store.get_all_locations("test-plant", "workers")
    assert len(all_locs) == 2
