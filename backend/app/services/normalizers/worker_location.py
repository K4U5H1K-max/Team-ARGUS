"""
Normaliser for Worker Location events.

Converts a validated ``WorkerLocationEventRequest`` into a canonical IndustrialEvent.

Severity derivation logic:
- PANIC_ALARM → CRITICAL (worker in distress, immediate response required)
- UNAUTHORISED_ZONE_ACCESS → HIGH (safety breach)
- ACCESS_DENIED → MEDIUM (attempted entry without authorisation)
- MUSTER_CHECKIN → LOW (emergency muster in progress)
- All other location updates → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.worker_location import (
    WorkerLocationEventRequest,
    WorkerLocationEventType,
)
from app.services.normalizers.base import BaseNormalizer

_EVENT_TYPE_SEVERITY: dict[WorkerLocationEventType, EventSeverity] = {
    WorkerLocationEventType.PANIC_ALARM: EventSeverity.CRITICAL,
    WorkerLocationEventType.UNAUTHORISED_ZONE_ACCESS: EventSeverity.HIGH,
    WorkerLocationEventType.ACCESS_DENIED: EventSeverity.MEDIUM,
    WorkerLocationEventType.MUSTER_CHECKIN: EventSeverity.LOW,
    WorkerLocationEventType.ZONE_ENTRY: EventSeverity.INFO,
    WorkerLocationEventType.ZONE_EXIT: EventSeverity.INFO,
    WorkerLocationEventType.LOCATION_UPDATE: EventSeverity.INFO,
    WorkerLocationEventType.LONE_WORKER_CHECKIN: EventSeverity.INFO,
}


class WorkerLocationNormalizer(BaseNormalizer):
    """Converts WorkerLocationEventRequest into a canonical IndustrialEvent."""

    def normalize(
        self, request: WorkerLocationEventRequest, received_at: datetime
    ) -> IndustrialEvent:
        """
        Normalise a validated worker location event request into an IndustrialEvent.

        Args:
            request: Validated ``WorkerLocationEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "worker_id": payload.worker_id,
            "badge_id": payload.badge_id,
            "entry_type": payload.entry_type.value,
            "latitude": payload.latitude,
            "longitude": payload.longitude,
            "floor_level": payload.floor_level,
            "area_name": payload.area_name,
            "reader_id": payload.reader_id,
            "authorised_zones": payload.authorised_zones,
            "required_certifications": payload.required_certifications,
            "worker_certifications": payload.worker_certifications,
            "is_authorised": payload.is_authorised,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.WORKER_LOCATION,
            event_type=request.event_type.value,
            plant_id=request.plant_id,
            zone_id=request.zone_id,
            timestamp=request.timestamp,
            received_at=received_at,
            payload=serialised_payload,
            event_metadata=request.event_metadata,
            status=EventStatus.NORMALIZED,
            severity=severity,
            raw_source_id=request.raw_source_id,
        )

    @staticmethod
    def _derive_severity(request: WorkerLocationEventRequest) -> EventSeverity:
        """
        Derive severity from event type. Falls back to INFO for unknown types.
        """
        return _EVENT_TYPE_SEVERITY.get(request.event_type, EventSeverity.INFO)
