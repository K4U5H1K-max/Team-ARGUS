"""
Normaliser for Permit-to-Work events.

Converts a validated ``PermitEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- REJECTED permit → HIGH (safety officer rejected the work)
- EXPIRED permit (work stopped for active permit) → HIGH
- SUSPENDED permit → MEDIUM
- HOT_WORK / CONFINED_SPACE / RADIATION / DIVING permits → MEDIUM baseline
- All other approved/created/submitted states → LOW
- Closure/cancellation → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.permit import (
    PermitEventRequest,
    PermitEventType,
    PermitStatus,
    PermitType,
)
from app.services.normalizers.base import BaseNormalizer

# Permit types that carry inherently higher risk baseline
_HIGH_RISK_PERMIT_TYPES = frozenset({
    PermitType.HOT_WORK,
    PermitType.CONFINED_SPACE,
    PermitType.RADIATION,
    PermitType.DIVING,
    PermitType.ELECTRICAL_ISOLATION,
})


class PermitNormalizer(BaseNormalizer):
    """Converts PermitEventRequest into a canonical IndustrialEvent."""

    def normalize(self, request: PermitEventRequest, received_at: datetime) -> IndustrialEvent:
        """
        Normalise a validated PTW event request into an IndustrialEvent.

        Args:
            request: Validated ``PermitEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "permit_id": payload.permit_id,
            "permit_type": payload.permit_type.value,
            "permit_status": payload.permit_status.value,
            "issued_by": payload.issued_by,
            "issued_to": payload.issued_to,
            "valid_from": payload.valid_from.isoformat(),
            "valid_until": payload.valid_until.isoformat(),
            "work_description": payload.work_description,
            "hazards": payload.hazards,
            "required_ppe": payload.required_ppe,
            "isolation_points": payload.isolation_points,
            "rejection_reason": payload.rejection_reason,
            "approver_id": payload.approver_id,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.PERMIT_TO_WORK,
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
    def _derive_severity(request: PermitEventRequest) -> EventSeverity:
        """
        Derive severity from permit status transitions and permit type risk level.
        """
        payload = request.payload
        event_type = request.event_type

        # Terminal negative states
        if payload.permit_status == PermitStatus.REJECTED:
            return EventSeverity.HIGH

        if event_type == PermitEventType.PERMIT_EXPIRED:
            return EventSeverity.HIGH

        if payload.permit_status == PermitStatus.SUSPENDED:
            return EventSeverity.MEDIUM

        # Closure / cancellation
        if event_type in (
            PermitEventType.PERMIT_CLOSED,
            PermitEventType.PERMIT_CANCELLED,
        ):
            return EventSeverity.INFO

        # High-risk permit types carry a MEDIUM baseline when created/approved/active
        if payload.permit_type in _HIGH_RISK_PERMIT_TYPES:
            return EventSeverity.MEDIUM

        return EventSeverity.LOW
