"""
Snapshot Engine.

Provides methods for fetching full, immutable, point-in-time snapshots of 
the Digital Twin state. Utilizes the Projection Layer to build the data structures.
"""

from typing import Any

from app.digital_twin.projections.builder import ProjectionBuilder
from app.digital_twin.projections.models import (
    MachineProjection,
    MaintenanceProjection,
    PermitProjection,
    PlantProjection,
    SensorProjection,
    WorkerProjection,
    ZoneProjection,
)
from app.digital_twin.store.base import DigitalTwinStore


class SnapshotService:
    """
    Service to generate immutable state snapshots.
    """

    def __init__(self, store: DigitalTwinStore) -> None:
        self.builder = ProjectionBuilder(store)

    async def get_plant_snapshot(self, plant_id: str) -> PlantProjection | None:
        return await self.builder.build_plant(plant_id)

    async def get_zone_snapshot(self, zone_id: str) -> ZoneProjection | None:
        return await self.builder.build_zone(zone_id)

    async def get_sensor_snapshot(self, sensor_id: str) -> SensorProjection | None:
        return await self.builder.build_sensor(sensor_id)

    async def get_machine_snapshot(self, machine_id: str) -> MachineProjection | None:
        return await self.builder.build_machine(machine_id)

    async def get_worker_snapshot(self, worker_id: str) -> WorkerProjection | None:
        return await self.builder.build_worker(worker_id)

    async def get_permit_snapshot(self, permit_id: str) -> PermitProjection | None:
        return await self.builder.build_permit(permit_id)

    async def get_maintenance_snapshot(self, activity_id: str) -> MaintenanceProjection | None:
        return await self.builder.build_maintenance(activity_id)

    async def get_all_zones(self, plant_id: str) -> list[ZoneProjection]:
        # For simplicity in this phase, we fetch the plant and return its zones.
        plant = await self.get_plant_snapshot(plant_id)
        if plant:
            return plant.zones
        return []

    async def dump_snapshot(self, snapshot: Any) -> dict[str, Any]:
        """Convert a snapshot into a serializable dict."""
        if hasattr(snapshot, "model_dump"):
            return snapshot.model_dump(mode="json")
        return {}
