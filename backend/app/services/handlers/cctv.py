"""
Handler for CCTV Analytics events (Phase 1).

In Phase 1, this handler logs the normalised event and marks it as ROUTED.
In Phase 2, this handler will update the Digital Twin's visual awareness
layer, cross-reference detected persons with the personnel registry, and
notify the Risk Engine about fire, smoke, intrusion, and PPE violations.
"""

import structlog

from app.schemas.events.base import EventStatus, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class CCTVHandler(BaseEventHandler):
    """
    Phase 1 handler for CCTV Analytics events.

    Logs the event with detection-specific fields and marks it ROUTED.
    Extension point for Phase 2 visual intelligence layer and cross-source
    compound risk detection.
    """

    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised CCTV analytics event.

        Args:
            event: Normalised ``IndustrialEvent`` with source=CCTV.

        Returns:
            The event with status updated to ROUTED.
        """
        logger.info(
            "cctv_event_routed",
            event_id=str(event.event_id),
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            severity=event.severity.value,
            camera_id=event.payload.get("camera_id"),
            detection_type=event.payload.get("detection_type"),
            overall_confidence=event.payload.get("overall_confidence"),
            alert_triggered=event.payload.get("alert_triggered"),
            person_count=event.payload.get("person_count"),
            bounding_box_count=len(event.payload.get("bounding_boxes", [])),
            missing_ppe_count=len(event.payload.get("missing_ppe_items", [])),
        )

        return event.with_status(EventStatus.ROUTED)
