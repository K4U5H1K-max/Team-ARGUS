"""
Handler for Permit-to-Work events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will update the Digital Twin's active permit
registry, enforce zone-level permit conflicts (e.g. simultaneous hot work
and confined space permits in the same zone), and notify the Risk Engine
of permit state transitions.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class PermitHandler(BaseEventHandler):
    """
    Phase 1 handler for Permit-to-Work events.

    Logs the event with permit-specific fields and marks it ROUTED.
    Extension point for Phase 2 active permit tracking and zone conflict
    detection.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised Permit-to-Work event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=PERMIT_TO_WORK.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "permit_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            permit_id=event.payload.get("permit_id"),
            permit_type=event.payload.get("permit_type"),
            permit_status=event.payload.get("permit_status"),
            issued_by=event.payload.get("issued_by"),
            issued_to=event.payload.get("issued_to"),
        )

        return event.with_status(EventStatus.ROUTED)
