"""
Maintenance Manager.
"""

from app.digital_twin.entities.maintenance import MaintenanceActivity, MaintenanceStatus
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class MaintenanceManager(BaseManager[MaintenanceActivity]):
    """Manager for MaintenanceActivity entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, MaintenanceActivity)

    async def handle_status_update(
        self, activity_id: str, plant_id: str, zone_id: str, task_type: str, status: MaintenanceStatus
    ) -> MaintenanceActivity:
        """Update a maintenance activity's status."""
        activity = await self.get_or_create(
            activity_id, plant_id=plant_id, zone_id=zone_id, task_type=task_type
        )
        activity.update_status(status)
        await self.save(activity)
        return activity
