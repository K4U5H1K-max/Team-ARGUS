"""
Handler for Shift Log events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will update the Digital Twin's active personnel
roster, propagate permit and work order states between shifts, and notify
the Risk Engine when handover involves active incidents.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class ShiftHandler(BaseEventHandler):
    """
    Phase 1 handler for Shift Log events.

    Logs the event with shift-specific fields and marks it ROUTED.
    Extension point for Phase 2 personnel roster and permit propagation.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised shift log event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=SHIFT_LOG.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "shift_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            shift_id=event.payload.get("shift_id"),
            shift_type=event.payload.get("shift_type"),
            supervisor_id=event.payload.get("supervisor_id"),
            crew_count=event.payload.get("crew_count"),
            active_permit_count=len(event.payload.get("active_permit_ids", [])),
            incident_count=len(event.payload.get("incidents_during_shift", [])),
        )

        return event.with_status(EventStatus.ROUTED)
