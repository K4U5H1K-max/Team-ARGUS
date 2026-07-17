"""
Plant Manager.
"""

from app.digital_twin.entities.plant import Plant
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class PlantManager(BaseManager[Plant]):
    """Manager for Plant entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Plant)

    async def handle_status_update(self, plant_id: str, status: str, name: str | None = None) -> Plant:
        """Update the plant's overall status."""
        plant = await self.get_or_create(plant_id, name=name or f"Plant-{plant_id}")
        plant.update_status(status)
        await self.save(plant)
        return plant
