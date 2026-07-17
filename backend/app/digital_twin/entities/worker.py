"""
Worker Entity for the Digital Twin.

Represents the live state of a worker, including location and status.
"""

from typing import Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

WorkerStatus = Literal["on_shift", "off_shift", "break", "emergency"]

class Worker(BaseDigitalTwinEntity):
    """
    Domain entity representing a person on site.
    """

    plant_id: str | None = Field(default=None, description="ID of the plant the worker is currently in.")
    zone_id: str | None = Field(default=None, description="ID of the zone the worker is currently in.")
    
    name: str = Field(..., description="Name of the worker.")
    role: str = Field(default="operator", description="Role or clearance level.")
    status: WorkerStatus = Field(default="off_shift", description="Shift status.")
    
    # Optional active permit for the worker (could be a set of permits)
    active_permit_ids: set[str] = Field(default_factory=set)

    def update_location(self, plant_id: str, zone_id: str) -> None:
        """Update the worker's physical location."""
        self.plant_id = plant_id
        self.zone_id = zone_id
        self.increment_version()

    def update_status(self, new_status: WorkerStatus) -> None:
        """Update the worker's shift or safety status."""
        self.status = new_status
        self.increment_version()

    def link_permit(self, permit_id: str) -> None:
        """Link an active permit to the worker."""
        self.active_permit_ids.add(permit_id)
        self.increment_version()

    def unlink_permit(self, permit_id: str) -> None:
        """Unlink an expired or closed permit."""
        if permit_id in self.active_permit_ids:
            self.active_permit_ids.remove(permit_id)
            self.increment_version()
