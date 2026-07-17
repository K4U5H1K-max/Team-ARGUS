"""
Event schemas package for the ARGUS event ingestion pipeline.

Exports all schemas needed by the ingestion pipeline:
- Base unified model (IndustrialEvent, enums, EventResponse)
- Source-specific request schemas for each of the 7 supported sources
"""

from app.schemas.events.base import (
    EventResponse,
    EventSeverity,
    EventSource,
    EventStatus,
    IndustrialEvent,
)
from app.schemas.events.cctv import CCTVEventRequest
from app.schemas.events.maintenance import MaintenanceEventRequest
from app.schemas.events.permit import PermitEventRequest
from app.schemas.events.scada import SCADAEventRequest
from app.schemas.events.sensor import SensorEventRequest
from app.schemas.events.shift import ShiftEventRequest
from app.schemas.events.worker_location import WorkerLocationEventRequest

__all__ = [
    "EventSource",
    "EventStatus",
    "EventSeverity",
    "IndustrialEvent",
    "EventResponse",
    "SensorEventRequest",
    "SCADAEventRequest",
    "PermitEventRequest",
    "MaintenanceEventRequest",
    "ShiftEventRequest",
    "WorkerLocationEventRequest",
    "CCTVEventRequest",
]
