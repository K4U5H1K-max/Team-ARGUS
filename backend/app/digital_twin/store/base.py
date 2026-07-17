"""
Digital Twin Store Protocol.

Defines the abstract interface for the Digital Twin state storage.
This ensures the Managers are decoupled from the specific storage technology.
"""

from typing import Protocol, TypeVar

from app.digital_twin.entities.base import BaseDigitalTwinEntity

T = TypeVar("T", bound=BaseDigitalTwinEntity)


class DigitalTwinStore(Protocol):
    """
    Protocol for the Digital Twin live state store.
    """

    async def get_entity(self, entity_id: str, entity_type: type[T]) -> T | None:
        """
        Retrieve an entity by its ID and cast it to the provided type.
        
        Args:
            entity_id: The unique identifier.
            entity_type: The expected Pydantic model class.
            
        Returns:
            The parsed entity or None if not found.
        """
        ...

    async def save_entity(self, entity: BaseDigitalTwinEntity) -> None:
        """
        Save or update an entity in the store.
        
        Args:
            entity: The entity to save.
        """
        ...

    async def delete_entity(self, entity_id: str) -> None:
        """
        Remove an entity from the store.
        
        Args:
            entity_id: The unique identifier.
        """
        ...

    async def get_entities_by_zone(self, zone_id: str, entity_type: type[T]) -> list[T]:
        """
        Retrieve all entities of a specific type located in a given zone.
        
        Args:
            zone_id: The zone identifier.
            entity_type: The expected Pydantic model class.
            
        Returns:
            A list of parsed entities.
        """
        ...

    async def get_entities_by_plant(self, plant_id: str, entity_type: type[T]) -> list[T]:
        """
        Retrieve all entities of a specific type located in a given plant.
        
        Args:
            plant_id: The plant identifier.
            entity_type: The expected Pydantic model class.
            
        Returns:
            A list of parsed entities.
        """
        ...
