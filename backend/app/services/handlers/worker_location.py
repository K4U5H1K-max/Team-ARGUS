"""
Handler for Worker Location events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will update the Digital Twin's live personnel
location map, enforce zone access control rules, trigger emergency muster
tracking, and notify the Risk Engine about unauthorised zone access.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class WorkerLocationHandler(BaseEventHandler):
    """
    Phase 1 handler for Worker Location events.

    Logs the event with location-specific fields and marks it ROUTED.
    Extension point for Phase 2 live personnel tracking and access control.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised worker location event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=WORKER_LOCATION.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "worker_location_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            worker_id=event.payload.get("worker_id"),
            badge_id=event.payload.get("badge_id"),
            entry_type=event.payload.get("entry_type"),
            is_authorised=event.payload.get("is_authorised"),
            area_name=event.payload.get("area_name"),
        )

        return event.with_status(EventStatus.ROUTED)
