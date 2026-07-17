"""
Projection Builder.

Service responsible for transforming raw Digital Twin domain entities into 
optimized Read Models (Projections).
"""

from typing import TypeVar

from app.digital_twin.entities.machine import Machine
from app.digital_twin.entities.maintenance import MaintenanceActivity
from app.digital_twin.entities.permit import Permit
from app.digital_twin.entities.plant import Plant
from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.entities.worker import Worker
from app.digital_twin.entities.zone import Zone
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

T = TypeVar("T")


class ProjectionBuilder:
    """
    Constructs CQRS read models dynamically by fetching and assembling raw domain entities.
    """

    def __init__(self, store: DigitalTwinStore) -> None:
        self.store = store

    async def build_sensor(self, entity_id: str) -> SensorProjection | None:
        entity = await self.store.get_entity(entity_id, Sensor)
        if not entity:
            return None
        return SensorProjection(
            id=entity.id,
            updated_at=entity.updated_at,
            version=entity.version,
            plant_id=entity.plant_id,
            zone_id=entity.zone_id,
            sensor_type=entity.sensor_type,
            status=entity.status,
            current_value=entity.current_value,
            unit=entity.unit,
            reading_quality=entity.reading_quality,
        )

    async def build_machine(self, entity_id: str) -> MachineProjection | None:
        entity = await self.store.get_entity(entity_id, Machine)
        if not entity:
            return None
        return MachineProjection(
            id=entity.id,
            updated_at=entity.updated_at,
            version=entity.version,
            plant_id=entity.plant_id,
            zone_id=entity.zone_id,
            name=entity.name,
            status=entity.status,
            parameters=entity.parameters,
        )

    async def build_worker(self, entity_id: str) -> WorkerProjection | None:
        entity = await self.store.get_entity(entity_id, Worker)
        if not entity:
            return None
        return WorkerProjection(
            id=entity.id,
            updated_at=entity.updated_at,
            version=entity.version,
            plant_id=entity.plant_id,
            zone_id=entity.zone_id,
            name=entity.name,
            role=entity.role,
            status=entity.status,
            active_permit_ids=list(entity.active_permit_ids),
        )

    async def build_permit(self, entity_id: str) -> PermitProjection | None:
        entity = await self.store.get_entity(entity_id, Permit)
        if not entity:
            return None
        return PermitProjection(
            id=entity.id,
            updated_at=entity.updated_at,
            version=entity.version,
            plant_id=entity.plant_id,
            zone_id=entity.zone_id,
            permit_type=entity.permit_type,
            status=entity.status,
            worker_ids=list(entity.worker_ids),
        )

    async def build_maintenance(self, entity_id: str) -> MaintenanceProjection | None:
        entity = await self.store.get_entity(entity_id, MaintenanceActivity)
        if not entity:
            return None
        return MaintenanceProjection(
            id=entity.id,
            updated_at=entity.updated_at,
            version=entity.version,
            plant_id=entity.plant_id,
            zone_id=entity.zone_id,
            machine_id=entity.machine_id,
            task_type=entity.task_type,
            status=entity.status,
        )

    async def build_zone(self, zone_id: str) -> ZoneProjection | None:
        """
        Builds a rich ZoneProjection by recursively fetching all entities currently
        located within this zone.
        """
        zone = await self.store.get_entity(zone_id, Zone)
        if not zone:
            return None

        # Fetch child entities concurrently using the store's secondary indices
        raw_sensors = await self.store.get_entities_by_zone(zone_id, Sensor)
        raw_machines = await self.store.get_entities_by_zone(zone_id, Machine)
        raw_workers = await self.store.get_entities_by_zone(zone_id, Worker)
        raw_permits = await self.store.get_entities_by_zone(zone_id, Permit)
        raw_maintenance = await self.store.get_entities_by_zone(zone_id, MaintenanceActivity)

        # Assemble the projection
        return ZoneProjection(
            id=zone.id,
            updated_at=zone.updated_at,
            version=zone.version,
            plant_id=zone.plant_id,
            name=zone.name,
            risk_level=zone.risk_level,
            sensors=[
                SensorProjection(
                    id=s.id, updated_at=s.updated_at, version=s.version,
                    plant_id=s.plant_id, zone_id=s.zone_id, sensor_type=s.sensor_type,
                    status=s.status, current_value=s.current_value, unit=s.unit, reading_quality=s.reading_quality
                ) for s in raw_sensors
            ],
            machines=[
                MachineProjection(
                    id=m.id, updated_at=m.updated_at, version=m.version,
                    plant_id=m.plant_id, zone_id=m.zone_id, name=m.name, status=m.status, parameters=m.parameters
                ) for m in raw_machines
            ],
            workers=[
                WorkerProjection(
                    id=w.id, updated_at=w.updated_at, version=w.version,
                    plant_id=w.plant_id, zone_id=w.zone_id, name=w.name, role=w.role, status=w.status,
                    active_permit_ids=list(w.active_permit_ids)
                ) for w in raw_workers
            ],
            active_permits=[
                PermitProjection(
                    id=p.id, updated_at=p.updated_at, version=p.version,
                    plant_id=p.plant_id, zone_id=p.zone_id, permit_type=p.permit_type, status=p.status,
                    worker_ids=list(p.worker_ids)
                ) for p in raw_permits
            ],
            maintenance_activities=[
                MaintenanceProjection(
                    id=ma.id, updated_at=ma.updated_at, version=ma.version,
                    plant_id=ma.plant_id, zone_id=ma.zone_id, machine_id=ma.machine_id, task_type=ma.task_type, status=ma.status
                ) for ma in raw_maintenance
            ]
        )

    async def build_plant(self, plant_id: str) -> PlantProjection | None:
        """
        Builds a rich PlantProjection by recursively fetching all zones within the plant.
        """
        plant = await self.store.get_entity(plant_id, Plant)
        if not plant:
            return None

        zones = []
        total_workers = 0
        total_permits = 0
        critical_zones = 0

        # Build each zone sequentially (could be optimized with asyncio.gather)
        for zone_id in plant.zone_ids:
            zp = await self.build_zone(zone_id)
            if zp:
                zones.append(zp)
                total_workers += len(zp.workers)
                total_permits += len(zp.active_permits)
                if zp.risk_level == "critical":
                    critical_zones += 1

        return PlantProjection(
            id=plant.id,
            updated_at=plant.updated_at,
            version=plant.version,
            name=plant.name,
            status=plant.status,
            zones=zones,
            total_workers_on_site=total_workers,
            total_active_permits=total_permits,
            critical_zones_count=critical_zones,
        )
