"""
Normaliser for Shift Log events.

Converts a validated ``ShiftEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- EMERGENCY shift type → HIGH (emergency response shift activated)
- Incident reported events → HIGH
- Shift handover with incidents during shift → MEDIUM
- Normal shift events → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.shift import ShiftEventRequest, ShiftEventType, ShiftType
from app.services.normalizers.base import BaseNormalizer


class ShiftNormalizer(BaseNormalizer):
    """Converts ShiftEventRequest into a canonical IndustrialEvent."""

    def normalize(self, request: ShiftEventRequest, received_at: datetime) -> IndustrialEvent:
        """
        Normalise a validated shift log event request into an IndustrialEvent.

        Args:
            request: Validated ``ShiftEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "shift_id": payload.shift_id,
            "shift_type": payload.shift_type.value,
            "supervisor_id": payload.supervisor_id,
            "outgoing_supervisor_id": payload.outgoing_supervisor_id,
            "crew_count": payload.crew_count,
            "active_permit_ids": payload.active_permit_ids,
            "open_work_order_ids": payload.open_work_order_ids,
            "handover_notes": payload.handover_notes,
            "incidents_during_shift": payload.incidents_during_shift,
            "production_targets_met": payload.production_targets_met,
            "safety_observations": payload.safety_observations,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.SHIFT_LOG,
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
    def _derive_severity(request: ShiftEventRequest) -> EventSeverity:
        """
        Derive severity from shift type and event characteristics.
        """
        payload = request.payload

        # Emergency shifts are always HIGH
        if payload.shift_type == ShiftType.EMERGENCY:
            return EventSeverity.HIGH

        # Incident reports are always HIGH
        if request.event_type == ShiftEventType.INCIDENT_REPORTED:
            return EventSeverity.HIGH

        # Handover with recorded incidents during the outgoing shift → MEDIUM
        if (
            request.event_type == ShiftEventType.SHIFT_HANDOVER
            and payload.incidents_during_shift
        ):
            return EventSeverity.MEDIUM

        return EventSeverity.INFO
