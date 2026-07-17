from unittest.mock import AsyncMock

import pytest
from redis.asyncio import Redis

from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.store.redis_store import RedisDigitalTwinStore


@pytest.fixture
def mock_redis():
    redis = AsyncMock(spec=Redis)
    # Provide a pipeline mock
    pipeline_mock = AsyncMock()
    redis.pipeline.return_value = pipeline_mock
    return redis


@pytest.fixture
def store(mock_redis):
    return RedisDigitalTwinStore(mock_redis)


@pytest.mark.asyncio
async def test_save_and_get_entity(store, mock_redis):
    sensor = Sensor(id="sensor-1", plant_id="plant-1", zone_id="zone-1", sensor_type="temperature")
    
    await store.save_entity(sensor)
    
    # Check that pipeline was used to save
    pipeline_mock = mock_redis.pipeline.return_value
    pipeline_mock.set.assert_called_with("dt:entity:sensor-1", sensor.model_dump_json())
    pipeline_mock.sadd.assert_any_call("dt:index:zone:zone-1:Sensor", "sensor-1")
    pipeline_mock.sadd.assert_any_call("dt:index:plant:plant-1:Sensor", "sensor-1")
    pipeline_mock.execute.assert_called_once()
    
    # Test getting entity
    mock_redis.get.return_value = sensor.model_dump_json().encode("utf-8")
    
    retrieved = await store.get_entity("sensor-1", Sensor)
    assert retrieved is not None
    assert retrieved.id == "sensor-1"
    assert retrieved.plant_id == "plant-1"
    
    mock_redis.get.assert_called_with("dt:entity:sensor-1")
