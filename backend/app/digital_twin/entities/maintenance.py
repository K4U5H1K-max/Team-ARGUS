"""
Maintenance Activity Entity for the Digital Twin.

Represents the live state of a maintenance activity.
"""

from typing import Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

MaintenanceStatus = Literal["scheduled", "in_progress", "completed", "cancelled"]

class MaintenanceActivity(BaseDigitalTwinEntity):
    """
    Domain entity representing an ongoing maintenance task.
    """

    plant_id: str = Field(..., description="ID of the plant.")
    zone_id: str = Field(..., description="ID of the zone where maintenance is occurring.")
    
    machine_id: str | None = Field(default=None, description="Optional ID of the specific machine being maintained.")
    task_type: str = Field(..., description="Type of maintenance (e.g. inspection, repair).")
    status: MaintenanceStatus = Field(default="scheduled", description="Current status of the activity.")

    def update_status(self, new_status: MaintenanceStatus) -> None:
        """Update the maintenance activity status."""
        self.status = new_status
        self.increment_version()
