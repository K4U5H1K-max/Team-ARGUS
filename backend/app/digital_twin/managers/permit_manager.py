"""
Permit Manager.
"""

from app.digital_twin.entities.permit import Permit, PermitStatus
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class PermitManager(BaseManager[Permit]):
    """Manager for Permit entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Permit)

    async def handle_status_update(
        self, permit_id: str, plant_id: str, zone_id: str, permit_type: str, status: PermitStatus
    ) -> Permit:
        """Update a permit's status."""
        permit = await self.get_or_create(
            permit_id, plant_id=plant_id, zone_id=zone_id, permit_type=permit_type
        )
        permit.update_status(status)
        await self.save(permit)
        return permit
