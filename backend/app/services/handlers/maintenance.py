"""
Handler for Maintenance events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will update the Digital Twin's equipment state
(equipment tagged as UNDER_MAINTENANCE or BROKEN), track mean-time-to-repair
metrics, and notify the Risk Engine when critical or emergency work orders
are raised.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class MaintenanceHandler(BaseEventHandler):
    """
    Phase 1 handler for Maintenance events.

    Logs the event with work-order-specific fields and marks it ROUTED.
    Extension point for Phase 2 equipment state tracking.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised maintenance event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=MAINTENANCE.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "maintenance_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            work_order_id=event.payload.get("work_order_id"),
            equipment_id=event.payload.get("equipment_id"),
            maintenance_type=event.payload.get("maintenance_type"),
            priority=event.payload.get("priority"),
            work_order_status=event.payload.get("work_order_status"),
        )

        return event.with_status(EventStatus.ROUTED)
