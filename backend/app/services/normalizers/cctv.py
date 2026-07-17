"""
Normaliser for CCTV analytics events.

Converts a validated ``CCTVEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- FIRE_DETECTED → CRITICAL
- SMOKE_DETECTED → CRITICAL
- FALL_DETECTED → CRITICAL (potential serious injury)
- PPE_VIOLATION → HIGH (immediate safety compliance breach)
- INTRUSION_DETECTED → HIGH
- LOITERING_DETECTED → MEDIUM
- CROWD_DETECTED → MEDIUM
- VEHICLE_DETECTED → LOW
- PERSON_DETECTED, PPE_COMPLIANT, ABANDONED_OBJECT → INFO

Additionally, alert_triggered=True escalates severity by one level (capped at CRITICAL).
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.cctv import CCTVEventRequest, DetectionType
from app.services.normalizers.base import BaseNormalizer

_DETECTION_SEVERITY: dict[DetectionType, EventSeverity] = {
    DetectionType.FIRE_DETECTED: EventSeverity.CRITICAL,
    DetectionType.SMOKE_DETECTED: EventSeverity.CRITICAL,
    DetectionType.FALL_DETECTED: EventSeverity.CRITICAL,
    DetectionType.PPE_VIOLATION: EventSeverity.HIGH,
    DetectionType.INTRUSION_DETECTED: EventSeverity.HIGH,
    DetectionType.LOITERING_DETECTED: EventSeverity.MEDIUM,
    DetectionType.CROWD_DETECTED: EventSeverity.MEDIUM,
    DetectionType.ABANDONED_OBJECT: EventSeverity.MEDIUM,
    DetectionType.VEHICLE_DETECTED: EventSeverity.LOW,
    DetectionType.PERSON_DETECTED: EventSeverity.INFO,
    DetectionType.PPE_COMPLIANT: EventSeverity.INFO,
}

# Severity escalation order for alert_triggered escalation
_SEVERITY_ORDER = [
    EventSeverity.INFO,
    EventSeverity.LOW,
    EventSeverity.MEDIUM,
    EventSeverity.HIGH,
    EventSeverity.CRITICAL,
]


class CCTVNormalizer(BaseNormalizer):
    """Converts CCTVEventRequest into a canonical IndustrialEvent."""

    def normalize(self, request: CCTVEventRequest, received_at: datetime) -> IndustrialEvent:
        """
        Normalise a validated CCTV analytics event request into an IndustrialEvent.

        Args:
            request: Validated ``CCTVEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "camera_id": payload.camera_id,
            "camera_name": payload.camera_name,
            "detection_type": payload.detection_type.value,
            "overall_confidence": payload.overall_confidence,
            "bounding_boxes": [
                {
                    "x": bb.x,
                    "y": bb.y,
                    "width": bb.width,
                    "height": bb.height,
                    "label": bb.label,
                    "confidence": bb.confidence,
                    "track_id": bb.track_id,
                }
                for bb in payload.bounding_boxes
            ],
            "frame_timestamp": payload.frame_timestamp.isoformat(),
            "alert_triggered": payload.alert_triggered,
            "person_count": payload.person_count,
            "missing_ppe_items": [item.value for item in payload.missing_ppe_items],
            "analytics_engine": payload.analytics_engine,
            "frame_url": payload.frame_url,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.CCTV,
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
    def _derive_severity(request: CCTVEventRequest) -> EventSeverity:
        """
        Derive severity from detection type, escalating by one level when
        alert_triggered is True.
        """
        base_severity = _DETECTION_SEVERITY.get(
            request.payload.detection_type, EventSeverity.INFO
        )

        if request.payload.alert_triggered:
            current_index = _SEVERITY_ORDER.index(base_severity)
            escalated_index = min(current_index + 1, len(_SEVERITY_ORDER) - 1)
            return _SEVERITY_ORDER[escalated_index]

        return base_severity
