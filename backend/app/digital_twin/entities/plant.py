"""
Plant Entity for the Digital Twin.

Represents the top-level industrial facility.
"""

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity


class Plant(BaseDigitalTwinEntity):
    """
    Domain entity representing the entire industrial plant.
    """

    name: str = Field(..., description="Name of the plant.")
    status: str = Field(default="operational", description="Current overall status of the plant.")
    
    # Relationships
    zone_ids: set[str] = Field(default_factory=set, description="IDs of zones in this plant.")

    def update_status(self, new_status: str) -> None:
        """Mutate the plant's overall status."""
        self.status = new_status
        self.increment_version()

    def add_zone(self, zone_id: str) -> None:
        """Link a new zone to this plant."""
        if zone_id not in self.zone_ids:
            self.zone_ids.add(zone_id)
            self.increment_version()
