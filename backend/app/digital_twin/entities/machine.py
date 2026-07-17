"""
Machine Entity for the Digital Twin.

Represents the live state of a physical machine or equipment (e.g., via SCADA).
"""

from typing import Any, Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

MachineStatus = Literal["running", "idle", "maintenance", "fault", "offline"]

class Machine(BaseDigitalTwinEntity):
    """
    Domain entity representing heavy machinery or equipment.
    """

    plant_id: str = Field(..., description="ID of the plant this machine belongs to.")
    zone_id: str = Field(..., description="ID of the zone this machine is located in.")
    
    name: str = Field(..., description="Name of the machine.")
    status: MachineStatus = Field(default="offline", description="Operational status.")
    
    parameters: dict[str, Any] = Field(default_factory=dict, description="Live SCADA parameters.")

    def update_status(self, new_status: MachineStatus) -> None:
        """Mutate the machine's overall status."""
        self.status = new_status
        self.increment_version()

    def update_parameters(self, new_params: dict[str, Any]) -> None:
        """Update live SCADA parameters (merging with existing)."""
        self.parameters.update(new_params)
        self.increment_version()
