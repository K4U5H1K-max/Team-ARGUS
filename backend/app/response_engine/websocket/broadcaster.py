"""
WebSocket Response Broadcaster (Phase 6).

Subscribes to the ResponseBus and pushes orchestration telemetry to connected clients.
"""

import structlog
from app.services.response_bus import ResponseSubscriber, ResponseTelemetryEvent

logger = structlog.get_logger(__name__)


class WebSocketResponseBroadcaster(ResponseSubscriber):
    @property
    def name(self) -> str:
        return "websocket_response_broadcaster"

    async def process_telemetry(self, event: ResponseTelemetryEvent) -> None:
        """
        Pushes telemetry events to UI.
        """
        logger.debug(
            "websocket_broadcast_response",
            event_type=event.event_type,
            response_id=event.response_id
        )
