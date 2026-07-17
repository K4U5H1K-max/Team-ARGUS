"""
Worker location event request schema.

Validates events from worker location and access control systems (RTLS,
badge readers, mustering systems). These events track personnel movement
across plant zones, zone entries and exits, emergency muster responses,
and lone worker check-ins.

Worker location data is critical for emergency evacuation planning and
Zone-based access control enforcement in future phases.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class EntryType(str, Enum):
    """Classification of the worker location event."""

    ZONE_ENTRY = "zone_entry"
    ZONE_EXIT = "zone_exit"
    MUSTER_CHECKIN = "muster_checkin"
    LOCATION_UPDATE = "location_update"
    LONE_WORKER_CHECKIN = "lone_worker_checkin"
    PANIC_ALARM = "panic_alarm"
    ACCESS_DENIED = "access_denied"


class WorkerLocationEventType(str, Enum):
    """Valid event type identifiers for worker location events."""

    ZONE_ENTRY = "zone_entry"
    ZONE_EXIT = "zone_exit"
    MUSTER_CHECKIN = "muster_checkin"
    LOCATION_UPDATE = "location_update"
    LONE_WORKER_CHECKIN = "lone_worker_checkin"
    PANIC_ALARM = "panic_alarm"
    ACCESS_DENIED = "access_denied"
    UNAUTHORISED_ZONE_ACCESS = "unauthorised_zone_access"


class WorkerLocationPayload(BaseModel):
    """
    Validated payload for a worker location event.

    Attributes:
        worker_id: Unique identifier of the worker in the HR/personnel system.
        badge_id: Physical RFID badge or RTLS tag identifier.
        entry_type: Classification of this location event.
        latitude: GPS or RTLS latitude coordinate (-90 to 90).
        longitude: GPS or RTLS longitude coordinate (-180 to 180).
        floor_level: Floor or level identifier in a multi-storey facility.
        area_name: Human-readable name of the area (e.g. "Pump Room 3").
        reader_id: Identifier of the access reader or RTLS anchor that logged the event.
        authorised_zones: List of zone IDs the worker is currently authorised to enter.
        required_certifications: Certifications required to enter this zone.
        worker_certifications: Certifications held by the worker.
        is_authorised: Whether the worker is authorised to be in this zone.
    """

    worker_id: str = Field(
        ..., min_length=1, max_length=100, description="Worker personnel system ID."
    )
    badge_id: str = Field(
        ..., min_length=1, max_length=100, description="Physical badge or RTLS tag ID."
    )
    entry_type: EntryType = Field(..., description="Classification of location event.")
    latitude: float | None = Field(
        default=None,
        ge=-90.0,
        le=90.0,
        description="Latitude coordinate (WGS84).",
    )
    longitude: float | None = Field(
        default=None,
        ge=-180.0,
        le=180.0,
        description="Longitude coordinate (WGS84).",
    )
    floor_level: str | None = Field(
        default=None, max_length=20, description="Floor or level identifier."
    )
    area_name: str | None = Field(
        default=None, max_length=200, description="Human-readable area name."
    )
    reader_id: str | None = Field(
        default=None, max_length=100, description="Access reader or RTLS anchor ID."
    )
    authorised_zones: list[str] = Field(
        default_factory=list,
        description="Zone IDs the worker is currently authorised to enter.",
        max_length=200,
    )
    required_certifications: list[str] = Field(
        default_factory=list,
        description="Certifications required for this zone.",
        max_length=50,
    )
    worker_certifications: list[str] = Field(
        default_factory=list,
        description="Certifications currently held by the worker.",
        max_length=50,
    )
    is_authorised: bool = Field(
        default=True, description="Whether the worker is authorised to be in this zone."
    )

    @model_validator(mode="after")
    def validate_coordinates_paired(self) -> "WorkerLocationPayload":
        """Latitude and longitude must both be present or both absent."""
        has_lat = self.latitude is not None
        has_lon = self.longitude is not None
        if has_lat != has_lon:
            raise ValueError(
                "latitude and longitude must both be provided together, or both omitted."
            )
        return self


class WorkerLocationEventRequest(BaseModel):
    """Inbound request schema for POST /api/v1/events/worker-location."""

    plant_id: str = Field(..., min_length=1, max_length=100)
    zone_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(
        ..., description="UTC timestamp of the location event."
    )
    event_type: WorkerLocationEventType = Field(
        ..., description="Worker location event subtype."
    )
    payload: WorkerLocationPayload = Field(
        ..., description="Worker location event payload."
    )
    event_metadata: dict[str, Any] = Field(default_factory=dict)
    raw_source_id: str | None = Field(default=None, max_length=255)

    @field_validator("timestamp", mode="before")
    @classmethod
    def ensure_utc(cls, v: Any) -> datetime:
        """Ensure the timestamp is UTC-aware."""
        if isinstance(v, str):
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
            return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=UTC)
        return v
