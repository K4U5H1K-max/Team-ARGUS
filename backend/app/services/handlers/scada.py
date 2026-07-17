"""
Handler for SCADA system events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will trigger Digital Twin updates for the SCADA
tag's associated equipment (valve positions, pump states, process variables),
and will notify the Risk Engine when alarms are raised.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class SCADAHandler(BaseEventHandler):
    """
    Phase 1 handler for SCADA system events.

    Logs the event with SCADA-specific fields and marks it ROUTED.
    Extension point for Phase 2 Digital Twin equipment state updates
    and alarm routing.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised SCADA event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=SCADA.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "scada_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            system_id=event.payload.get("system_id"),
            tag=event.payload.get("tag"),
            value=event.payload.get("value"),
            alarm_state=event.payload.get("alarm_state"),
            alarm_priority=event.payload.get("alarm_priority"),
        )

        return event.with_status(EventStatus.ROUTED)
