"""
Redis implementation of the Digital Twin Store.

Uses standard Redis keys to store JSON-serialized entities, and Redis Sets
to maintain secondary indices for relationship lookups (e.g. by zone or plant).
"""

from typing import TypeVar

import structlog
from redis.asyncio import Redis

from app.digital_twin.entities.base import BaseDigitalTwinEntity
from app.digital_twin.store.base import DigitalTwinStore

logger = structlog.get_logger(__name__)

T = TypeVar("T", bound=BaseDigitalTwinEntity)

class RedisDigitalTwinStore(DigitalTwinStore):
    """
    Redis-backed Digital Twin Store.
    
    Keyspace schema:
    - Entity JSON: `dt:entity:{entity_id}`
    - Zone Index: `dt:index:zone:{zone_id}:{entity_class}` -> Set of entity_ids
    - Plant Index: `dt:index:plant:{plant_id}:{entity_class}` -> Set of entity_ids
    """

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    def _entity_key(self, entity_id: str) -> str:
        return f"dt:entity:{entity_id}"

    def _zone_index_key(self, zone_id: str, entity_class: str) -> str:
        return f"dt:index:zone:{zone_id}:{entity_class}"

    def _plant_index_key(self, plant_id: str, entity_class: str) -> str:
        return f"dt:index:plant:{plant_id}:{entity_class}"

    async def get_entity(self, entity_id: str, entity_type: type[T]) -> T | None:
        key = self._entity_key(entity_id)
        data = await self._redis.get(key)
        if not data:
            return None
        return entity_type.model_validate_json(data)

    async def save_entity(self, entity: BaseDigitalTwinEntity) -> None:
        key = self._entity_key(entity.id)
        
        # We need to maintain indices if this entity has location fields
        # This is a naive implementation; a production implementation might use
        # a Redis pipeline and handle index cleanup when locations change.
        pipeline = self._redis.pipeline()
        
        pipeline.set(key, entity.model_dump_json())
        
        entity_class = entity.__class__.__name__
        
        if hasattr(entity, "zone_id") and getattr(entity, "zone_id"):
            zone_id = getattr(entity, "zone_id")
            pipeline.sadd(self._zone_index_key(zone_id, entity_class), entity.id)
            
        if hasattr(entity, "plant_id") and getattr(entity, "plant_id"):
            plant_id = getattr(entity, "plant_id")
            pipeline.sadd(self._plant_index_key(plant_id, entity_class), entity.id)
            
        await pipeline.execute()
        
        logger.debug("redis_store_saved", entity_id=entity.id, entity_class=entity_class)

    async def delete_entity(self, entity_id: str) -> None:
        # Note: In a robust implementation, we would need to fetch the entity first
        # to remove it from indices before deleting the main key.
        key = self._entity_key(entity_id)
        await self._redis.delete(key)
        logger.debug("redis_store_deleted", entity_id=entity_id)

    async def get_entities_by_zone(self, zone_id: str, entity_type: type[T]) -> list[T]:
        entity_class = entity_type.__name__
        index_key = self._zone_index_key(zone_id, entity_class)
        
        entity_ids = await self._redis.smembers(index_key)
        if not entity_ids:
            return []
            
        keys = [self._entity_key(eid) for eid in entity_ids]
        raw_data = await self._redis.mget(keys)
        
        entities = []
        for data in raw_data:
            if data:
                entities.append(entity_type.model_validate_json(data))
                
        return entities

    async def get_entities_by_plant(self, plant_id: str, entity_type: type[T]) -> list[T]:
        entity_class = entity_type.__name__
        index_key = self._plant_index_key(plant_id, entity_class)
        
        entity_ids = await self._redis.smembers(index_key)
        if not entity_ids:
            return []
            
        keys = [self._entity_key(eid) for eid in entity_ids]
        raw_data = await self._redis.mget(keys)
        
        entities = []
        for data in raw_data:
            if data:
                entities.append(entity_type.model_validate_json(data))
                
        return entities
