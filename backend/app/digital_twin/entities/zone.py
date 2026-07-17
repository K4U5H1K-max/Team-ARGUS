"""
Zone Entity for the Digital Twin.

Represents a specific physical area or operational zone within a plant.
"""

from typing import Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

RiskLevel = Literal["low", "medium", "high", "critical"]

class Zone(BaseDigitalTwinEntity):
    """
    Domain entity representing a specific physical area within the plant.
    """

    plant_id: str = Field(..., description="ID of the plant this zone belongs to.")
    name: str = Field(..., description="Name of the zone.")
    risk_level: RiskLevel = Field(default="low", description="Current aggregated risk level.")
    
    # Relationships (tracked for fast lookup in projections)
    sensor_ids: set[str] = Field(default_factory=set)
    worker_ids: set[str] = Field(default_factory=set)
    machine_ids: set[str] = Field(default_factory=set)
    active_permit_ids: set[str] = Field(default_factory=set)

    def update_risk_level(self, new_level: RiskLevel) -> None:
        """Mutate the zone's computed risk level."""
        if self.risk_level != new_level:
            self.risk_level = new_level
            self.increment_version()

    def add_worker(self, worker_id: str) -> None:
        """Track a worker entering the zone."""
        if worker_id not in self.worker_ids:
            self.worker_ids.add(worker_id)
            self.increment_version()

    def remove_worker(self, worker_id: str) -> None:
        """Track a worker leaving the zone."""
        if worker_id in self.worker_ids:
            self.worker_ids.remove(worker_id)
            self.increment_version()
