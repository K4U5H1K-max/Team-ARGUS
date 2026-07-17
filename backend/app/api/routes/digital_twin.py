"""
REST API Layer for Digital Twin Projections.

Provides read-only access to the Digital Twin via the Projection Layer.
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.digital_twin import get_snapshot_service
from app.digital_twin.projections.models import (
    MachineProjection,
    MaintenanceProjection,
    PermitProjection,
    PlantProjection,
    SensorProjection,
    WorkerProjection,
    ZoneProjection,
)
from app.digital_twin.snapshots.service import SnapshotService

router = APIRouter()


@router.get("", response_model=PlantProjection)
async def get_digital_twin_root(
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get the full digital twin snapshot for the main plant."""
    # Assuming "plant-1" is the main plant for now
    plant = await service.get_plant_snapshot("plant-1")
    if not plant:
        raise HTTPException(status_code=404, detail="Digital Twin not initialized.")
    return plant


@router.get("/plant", response_model=PlantProjection)
async def get_plant(
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get the plant projection."""
    plant = await service.get_plant_snapshot("plant-1")
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found.")
    return plant


@router.get("/zones", response_model=list[ZoneProjection])
async def get_zones(
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get all zone projections."""
    return await service.get_all_zones("plant-1")


@router.get("/zones/{zone_id}", response_model=ZoneProjection)
async def get_zone(
    zone_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific zone projection."""
    zone = await service.get_zone_snapshot(zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found.")
    return zone


@router.get("/workers/{worker_id}", response_model=WorkerProjection)
async def get_worker(
    worker_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific worker projection."""
    worker = await service.get_worker_snapshot(worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found.")
    return worker


@router.get("/machines/{machine_id}", response_model=MachineProjection)
async def get_machine(
    machine_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific machine projection."""
    machine = await service.get_machine_snapshot(machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found.")
    return machine


@router.get("/sensors/{sensor_id}", response_model=SensorProjection)
async def get_sensor(
    sensor_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific sensor projection."""
    sensor = await service.get_sensor_snapshot(sensor_id)
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found.")
    return sensor


@router.get("/permits/{permit_id}", response_model=PermitProjection)
async def get_permit(
    permit_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific permit projection."""
    permit = await service.get_permit_snapshot(permit_id)
    if not permit:
        raise HTTPException(status_code=404, detail="Permit not found.")
    return permit


@router.get("/maintenance/{activity_id}", response_model=MaintenanceProjection)
async def get_maintenance(
    activity_id: str,
    service: SnapshotService = Depends(get_snapshot_service),
) -> Any:
    """Get a specific maintenance activity projection."""
    activity = await service.get_maintenance_snapshot(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Maintenance activity not found.")
    return activity
