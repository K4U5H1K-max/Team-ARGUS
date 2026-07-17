"""
Digital Twin FastAPI Dependencies.
"""

from fastapi import Depends
from redis.asyncio import Redis

from app.dependencies.redis import get_redis
from app.digital_twin.snapshots.service import SnapshotService
from app.digital_twin.store.redis_store import RedisDigitalTwinStore


def get_snapshot_service(redis: Redis = Depends(get_redis)) -> SnapshotService:
    """Provides a SnapshotService instance for route handlers."""
    store = RedisDigitalTwinStore(redis)
    return SnapshotService(store)
