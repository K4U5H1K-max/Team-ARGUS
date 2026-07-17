"""
Permit Entity for the Digital Twin.

Represents the live state of a Permit-to-Work.
"""

from typing import Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

PermitStatus = Literal["issued", "active", "suspended", "closed", "revoked"]

class Permit(BaseDigitalTwinEntity):
    """
    Domain entity representing a Permit-to-Work.
    """

    plant_id: str = Field(..., description="ID of the plant this permit applies to.")
    zone_id: str = Field(..., description="ID of the zone this permit applies to.")
    
    permit_type: str = Field(..., description="Type of work (e.g. hot_work, confined_space).")
    status: PermitStatus = Field(default="issued", description="Current status of the permit.")
    
    # Relationships
    worker_ids: set[str] = Field(default_factory=set, description="Workers authorised under this permit.")

    def update_status(self, new_status: PermitStatus) -> None:
        """Update the permit status."""
        self.status = new_status
        self.increment_version()

    def add_worker(self, worker_id: str) -> None:
        """Add an authorised worker."""
        if worker_id not in self.worker_ids:
            self.worker_ids.add(worker_id)
            self.increment_version()

    def remove_worker(self, worker_id: str) -> None:
        """Remove a worker from the permit."""
        if worker_id in self.worker_ids:
            self.worker_ids.remove(worker_id)
            self.increment_version()
