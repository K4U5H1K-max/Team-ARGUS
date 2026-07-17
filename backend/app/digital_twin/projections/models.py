"""
CQRS Read Models (Projections) for the Digital Twin.

These models expose the Digital Twin state securely to external consumers.
They differ from the core domain entities by flattening nested objects, aggregating
related state, and removing internal metadata or versioning overhead where not needed.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BaseProjection(BaseModel):
    """Common fields for all read models."""
    id: str = Field(..., description="Unique identifier.")
    updated_at: datetime = Field(..., description="Timestamp of the latest mutation.")
    version: int = Field(..., description="Current state version.")


class SensorProjection(BaseProjection):
    """Optimized read model for a Sensor."""
    plant_id: str
    zone_id: str
    sensor_type: str
    status: str
    current_value: float | None = None
    unit: str | None = None
    reading_quality: str


class MachineProjection(BaseProjection):
    """Optimized read model for a Machine."""
    plant_id: str
    zone_id: str
    name: str
    status: str
    parameters: dict[str, Any]


class WorkerProjection(BaseProjection):
    """Optimized read model for a Worker."""
    plant_id: str | None
    zone_id: str | None
    name: str
    role: str
    status: str
    active_permit_ids: list[str] = Field(default_factory=list)


class PermitProjection(BaseProjection):
    """Optimized read model for a Permit."""
    plant_id: str
    zone_id: str
    permit_type: str
    status: str
    worker_ids: list[str] = Field(default_factory=list)


class MaintenanceProjection(BaseProjection):
    """Optimized read model for Maintenance Activity."""
    plant_id: str
    zone_id: str
    machine_id: str | None = None
    task_type: str
    status: str


class ZoneProjection(BaseProjection):
    """
    Rich read model for a Zone.
    Aggregates the physical zone state along with all actors and objects currently inside it.
    """
    plant_id: str
    name: str
    risk_level: str
    
    # Aggregated state (children)
    sensors: list[SensorProjection] = Field(default_factory=list)
    machines: list[MachineProjection] = Field(default_factory=list)
    workers: list[WorkerProjection] = Field(default_factory=list)
    active_permits: list[PermitProjection] = Field(default_factory=list)
    maintenance_activities: list[MaintenanceProjection] = Field(default_factory=list)


class PlantProjection(BaseProjection):
    """
    Rich read model for a Plant.
    Aggregates the overall plant status with nested Zone projections.
    """
    name: str
    status: str
    
    # Nested rich zone states
    zones: list[ZoneProjection] = Field(default_factory=list)
    
    # Summary analytics computed at projection time
    total_workers_on_site: int = Field(default=0)
    total_active_permits: int = Field(default=0)
    critical_zones_count: int = Field(default=0)
