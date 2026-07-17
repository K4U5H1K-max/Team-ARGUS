"""
WebSocket connection manager for the ARGUS backend.

Maintains a registry of active WebSocket connections and provides methods
to connect, disconnect, and broadcast messages.

Phase 0 implementation uses an in-memory registry.  This means connections
are not shared across multiple Uvicorn worker processes.  In Phase 2+, this
will be replaced by a Redis pub/sub backed connection manager that enables
horizontal scaling across multiple backend instances.

The ``ConnectionManager`` is thread-safe within a single async event loop
(FastAPI's async model ensures that connection list mutations are not
concurrent within a single process).  It does NOT require locking because
Python's GIL and the async event loop's cooperative scheduling guarantee
that only one coroutine mutates the list at a time.
"""

import json
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import structlog
from fastapi import WebSocket
from starlette.websockets import WebSocketState

logger = structlog.get_logger(__name__)


@dataclass
class WebSocketConnection:
    """
    Represents a single active WebSocket connection.

    Attributes:
        connection_id: Unique identifier assigned to this connection on accept.
        websocket: The underlying Starlette WebSocket object.
        connected_at: UTC timestamp when the connection was established.
        client_metadata: Optional dict of metadata provided by the client on connect.
    """

    connection_id: str
    websocket: WebSocket
    connected_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    client_metadata: dict[str, Any] = field(default_factory=dict)


class ConnectionManager:
    """
    Manages the lifecycle and communication for all active WebSocket connections.

    Provides:
    - ``connect`` / ``disconnect`` lifecycle management.
    - ``send_personal_message`` for targeted messages.
    - ``broadcast`` for fan-out to all connected clients.
    - ``broadcast_to_group`` for topic-based fan-out (Phase 2 extension point).
    - Connection registry introspection (active count, metadata).
    """

    def __init__(self) -> None:
        # Keyed by connection_id for O(1) targeted sends and disconnects
        self._connections: dict[str, WebSocketConnection] = {}

    async def connect(
        self,
        websocket: WebSocket,
        client_metadata: dict[str, Any] | None = None,
    ) -> str:
        """
        Accept a WebSocket connection and register it.

        Args:
            websocket: The incoming WebSocket connection.
            client_metadata: Optional dict of metadata to associate with this
                             connection (e.g. user ID, plant zone, device type).

        Returns:
            The ``connection_id`` string assigned to this connection.
        """
        await websocket.accept()
        connection_id = str(uuid.uuid4())

        conn = WebSocketConnection(
            connection_id=connection_id,
            websocket=websocket,
            client_metadata=client_metadata or {},
        )
        self._connections[connection_id] = conn

        logger.info(
            "websocket_connected",
            connection_id=connection_id,
            total_connections=len(self._connections),
            client=websocket.client,
        )

        return connection_id

    def disconnect(self, connection_id: str) -> None:
        """
        Remove a WebSocket connection from the registry.

        This method does NOT close the underlying socket — the caller is
        responsible for closing it.  Calling ``disconnect`` on an unknown
        ``connection_id`` is a no-op.

        Args:
            connection_id: The ID of the connection to remove.
        """
        removed = self._connections.pop(connection_id, None)
        if removed is not None:
            logger.info(
                "websocket_disconnected",
                connection_id=connection_id,
                total_connections=len(self._connections),
            )

    async def send_personal_message(
        self,
        connection_id: str,
        message: dict[str, Any],
    ) -> bool:
        """
        Send a JSON message to a specific connected client.

        Args:
            connection_id: The target connection ID.
            message: A JSON-serialisable dict to send.

        Returns:
            ``True`` if the message was sent successfully, ``False`` if the
            connection was not found or the socket was no longer open.
        """
        conn = self._connections.get(connection_id)
        if conn is None:
            logger.warning("websocket_send_target_not_found", connection_id=connection_id)
            return False

        if conn.websocket.client_state != WebSocketState.CONNECTED:
            self.disconnect(connection_id)
            return False

        try:
            await conn.websocket.send_text(json.dumps(message, default=str))
            return True
        except Exception as exc:
            logger.error(
                "websocket_send_failed",
                connection_id=connection_id,
                error=str(exc),
            )
            self.disconnect(connection_id)
            return False

    async def broadcast(self, message: dict[str, Any]) -> int:
        """
        Broadcast a JSON message to all connected clients.

        Iterates over all active connections and sends the message.  Connections
        that fail to receive the message are automatically disconnected.

        Args:
            message: A JSON-serialisable dict to broadcast.

        Returns:
            The number of clients that successfully received the message.
        """
        if not self._connections:
            return 0

        payload = json.dumps(message, default=str)
        failed: list[str] = []
        sent_count = 0

        for connection_id, conn in list(self._connections.items()):
            if conn.websocket.client_state != WebSocketState.CONNECTED:
                failed.append(connection_id)
                continue
            try:
                await conn.websocket.send_text(payload)
                sent_count += 1
            except Exception as exc:
                logger.warning(
                    "websocket_broadcast_send_failed",
                    connection_id=connection_id,
                    error=str(exc),
                )
                failed.append(connection_id)

        for connection_id in failed:
            self.disconnect(connection_id)

        logger.debug(
            "websocket_broadcast_completed",
            sent_count=sent_count,
            failed_count=len(failed),
        )
        return sent_count

    @property
    def active_connection_count(self) -> int:
        """Return the number of currently active WebSocket connections."""
        return len(self._connections)

    def get_connection_ids(self) -> list[str]:
        """Return a list of all active connection IDs."""
        return list(self._connections.keys())


# Module-level singleton shared across the application lifetime
connection_manager: ConnectionManager = ConnectionManager()
