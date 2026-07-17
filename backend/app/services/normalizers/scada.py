"""
Normaliser for SCADA system events.

Converts a validated ``SCADAEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- ALARM state with CRITICAL priority → CRITICAL
- ALARM state with HIGH priority → HIGH
- ALARM state with MEDIUM priority → MEDIUM
- ALARM state with LOW or no priority → LOW
- Communication loss → HIGH
- Controller fault → HIGH
- All other cases → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.scada import AlarmPriority, AlarmState, SCADAEventRequest, SCADAEventType
from app.services.normalizers.base import BaseNormalizer


class SCADANormalizer(BaseNormalizer):
    """Converts SCADAEventRequest into a canonical IndustrialEvent."""

    def normalize(self, request: SCADAEventRequest, received_at: datetime) -> IndustrialEvent:
        """
        Normalise a validated SCADA event request into an IndustrialEvent.

        Args:
            request: Validated ``SCADAEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "system_id": payload.system_id,
            "tag": payload.tag,
            "value": payload.value,
            "previous_value": payload.previous_value,
            "engineering_unit": payload.engineering_unit,
            "alarm_state": payload.alarm_state.value,
            "alarm_priority": (
                payload.alarm_priority.value
                if payload.alarm_priority is not None
                else None
            ),
            "operator_id": payload.operator_id,
            "comment": payload.comment,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.SCADA,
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
    def _derive_severity(request: SCADAEventRequest) -> EventSeverity:
        """
        Derive operational severity from alarm state, priority, and event type.
        """
        payload = request.payload

        # Communication loss and controller faults are always HIGH
        if request.event_type in (
            SCADAEventType.COMMUNICATION_LOSS,
            SCADAEventType.CONTROLLER_FAULT,
        ):
            return EventSeverity.HIGH

        # Alarm state maps to priority-based severity
        if payload.alarm_state == AlarmState.ALARM:
            priority_map = {
                AlarmPriority.CRITICAL: EventSeverity.CRITICAL,
                AlarmPriority.HIGH: EventSeverity.HIGH,
                AlarmPriority.MEDIUM: EventSeverity.MEDIUM,
                AlarmPriority.LOW: EventSeverity.LOW,
            }
            if payload.alarm_priority is not None:
                return priority_map.get(payload.alarm_priority, EventSeverity.LOW)
            return EventSeverity.LOW

        return EventSeverity.INFO
