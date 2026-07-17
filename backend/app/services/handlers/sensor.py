"""
Handler for IoT Sensor events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will trigger a Digital Twin update for the
sensor's associated asset (e.g. update asset temperature reading,
evaluate threshold exceedances against the live asset model).
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class SensorHandler(BaseEventHandler):
    """
    Phase 1 handler for IoT Sensor events.

    Logs the event with sensor-specific fields and marks it ROUTED.
    The handler is the designated extension point for Phase 2 Digital Twin
    sensor data updates.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised sensor event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=IOT_SENSOR.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "sensor_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            device_id=event.payload.get("device_id"),
            sensor_type=event.payload.get("sensor_type"),
            value=event.payload.get("value"),
            unit=event.payload.get("unit"),
            reading_quality=event.payload.get("reading_quality"),
        )

        return event.with_status(EventStatus.ROUTED)
