"""
Digital Twin Broadcaster.

Responsible for distributing DigitalTwinChangeSet payloads to all connected
WebSocket clients via the ConnectionManager.
"""

import structlog

from app.api.websocket.manager import connection_manager
from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.services.changeset_bus import ChangeSetSubscriber

logger = structlog.get_logger(__name__)


class WebSocketChangeSetBroadcaster(ChangeSetSubscriber):
    """
    Subscribes to the ChangeSetBus and broadcasts DigitalTwinChangeSets
    to all active WebSockets.
    """

    @property
    def name(self) -> str:
        return "websocket_broadcaster"

    async def process_changeset(self, changeset: DigitalTwinChangeSet) -> None:
        """Broadcast a DigitalTwinChangeSet to all active WebSockets."""
        payload = {
            "event_type": "digital_twin_updated",
            "data": changeset.model_dump(mode="json")
        }
        
        sent = await connection_manager.broadcast(payload)
        logger.debug("changeset_broadcasted", changeset_id=changeset.changeset_id, sent_to=sent)
