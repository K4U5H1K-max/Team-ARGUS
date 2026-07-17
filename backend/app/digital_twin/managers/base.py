"""
Abstract Base Manager.
"""

from typing import Generic, TypeVar

import structlog

from app.digital_twin.entities.base import BaseDigitalTwinEntity
from app.digital_twin.store.base import DigitalTwinStore

logger = structlog.get_logger(__name__)

T = TypeVar("T", bound=BaseDigitalTwinEntity)

class BaseManager(Generic[T]):
    """
    Abstract base manager for a specific Digital Twin entity type.
    
    Attributes:
        store: The storage backend (e.g. Redis)
        entity_class: The Pydantic model class this manager handles.
    """

    def __init__(self, store: DigitalTwinStore, entity_class: type[T]) -> None:
        self.store = store
        self.entity_class = entity_class

    async def get(self, entity_id: str) -> T | None:
        """Fetch an entity by ID."""
        return await self.store.get_entity(entity_id, self.entity_class)

    async def save(self, entity: T) -> None:
        """Persist the mutated entity."""
        await self.store.save_entity(entity)
        
    async def get_or_create(self, entity_id: str, **kwargs) -> T:
        """
        Fetch an entity by ID, or construct a new instance if it does not exist.
        `kwargs` are passed to the entity constructor.
        """
        entity = await self.get(entity_id)
        if not entity:
            entity = self.entity_class(id=entity_id, **kwargs)
            logger.debug("manager_created_new_entity", type=self.entity_class.__name__, id=entity_id)
        return entity
