"""
Normaliser for Maintenance events.

Converts a validated ``MaintenanceEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- EMERGENCY priority → CRITICAL
- CRITICAL priority → HIGH
- Breakdown reported → HIGH
- HIGH priority → MEDIUM
- MEDIUM priority → LOW
- LOW priority → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.maintenance import (
    MaintenanceEventRequest,
    MaintenanceEventType,
    WorkOrderPriority,
)
from app.services.normalizers.base import BaseNormalizer

_PRIORITY_TO_SEVERITY: dict[WorkOrderPriority, EventSeverity] = {
    WorkOrderPriority.EMERGENCY: EventSeverity.CRITICAL,
    WorkOrderPriority.CRITICAL: EventSeverity.HIGH,
    WorkOrderPriority.HIGH: EventSeverity.MEDIUM,
    WorkOrderPriority.MEDIUM: EventSeverity.LOW,
    WorkOrderPriority.LOW: EventSeverity.INFO,
}


class MaintenanceNormalizer(BaseNormalizer):
    """Converts MaintenanceEventRequest into a canonical IndustrialEvent."""

    def normalize(
        self, request: MaintenanceEventRequest, received_at: datetime
    ) -> IndustrialEvent:
        """
        Normalise a validated maintenance event request into an IndustrialEvent.

        Args:
            request: Validated ``MaintenanceEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(request)

        serialised_payload = {
            "work_order_id": payload.work_order_id,
            "equipment_id": payload.equipment_id,
            "equipment_tag": payload.equipment_tag,
            "maintenance_type": payload.maintenance_type.value,
            "work_order_status": payload.work_order_status.value,
            "priority": payload.priority.value,
            "technician_id": payload.technician_id,
            "estimated_duration_hours": payload.estimated_duration_hours,
            "actual_duration_hours": payload.actual_duration_hours,
            "description": payload.description,
            "findings": payload.findings,
            "parts_used": payload.parts_used,
            "failure_code": payload.failure_code,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.MAINTENANCE,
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
    def _derive_severity(request: MaintenanceEventRequest) -> EventSeverity:
        """
        Derive severity from work order priority and event type.

        Breakdown reports bypass the priority mapping and are always HIGH.
        """
        if request.event_type == MaintenanceEventType.BREAKDOWN_REPORTED:
            return EventSeverity.HIGH

        return _PRIORITY_TO_SEVERITY.get(
            request.payload.priority, EventSeverity.INFO
        )
