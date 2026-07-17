"""
Spatial FastAPI Dependencies.
"""

from fastapi import Depends
from redis.asyncio import Redis

from app.dependencies.redis import get_redis
from app.spatial_intelligence.store import RedisSpatialStore
from app.spatial_intelligence.layout import PlantLayoutEngine

# We keep a singleton of PlantLayoutEngine for now (in a real app this might be DB-backed)
_plant_layout = PlantLayoutEngine("plant-1")


def get_spatial_store(redis: Redis = Depends(get_redis)) -> RedisSpatialStore:
    """Provides a RedisSpatialStore instance for route handlers."""
    return RedisSpatialStore(redis)


def get_layout_engine() -> PlantLayoutEngine:
    return _plant_layout
