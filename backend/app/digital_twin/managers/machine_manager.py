"""
Machine Manager.
"""

from typing import Any

from app.digital_twin.entities.machine import Machine, MachineStatus
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class MachineManager(BaseManager[Machine]):
    """Manager for Machine entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Machine)

    async def handle_status_update(
        self, machine_id: str, plant_id: str, zone_id: str, status: MachineStatus, name: str | None = None
    ) -> Machine:
        """Update a machine's overall status."""
        machine = await self.get_or_create(
            machine_id, plant_id=plant_id, zone_id=zone_id, name=name or f"Machine-{machine_id}"
        )
        machine.update_status(status)
        await self.save(machine)
        return machine

    async def handle_parameter_update(
        self, machine_id: str, plant_id: str, zone_id: str, params: dict[str, Any], name: str | None = None
    ) -> Machine:
        """Update live SCADA parameters for the machine."""
        machine = await self.get_or_create(
            machine_id, plant_id=plant_id, zone_id=zone_id, name=name or f"Machine-{machine_id}"
        )
        machine.update_parameters(params)
        await self.save(machine)
        return machine
