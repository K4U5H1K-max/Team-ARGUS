"""
WebSocket endpoint handler for the ARGUS backend.

Implements the ``/ws`` WebSocket endpoint that serves as the foundation
for all real-time event delivery in the ARGUS platform.

Phase 0 behaviour:
- Accepts any WebSocket connection.
- Sends a ``connection_established`` welcome message with the assigned
  connection ID.
- Echoes received text messages back to the sender (diagnostic aid).
- Handles clean disconnection (``WebSocketDisconnect``) and unexpected errors.

Phase 1+ will extend this to:
- Authenticate connections via a token query parameter.
- Route incoming messages to the appropriate event handler.
- Push Digital Twin state updates, risk alerts, and system notifications
  to subscribed clients.
"""

from datetime import UTC, datetime
from typing import Any

import structlog
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.api.websocket.manager import connection_manager

logger = structlog.get_logger(__name__)

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """
    Primary WebSocket endpoint for the ARGUS real-time event stream.

    Lifecycle:
    1. Accept the connection and assign a unique ``connection_id``.
    2. Send a ``connection_established`` confirmation message.
    3. Enter the receive loop — process incoming messages until the client
       disconnects or an error occurs.
    4. On disconnect or error, remove the connection from the manager.

    Args:
        websocket: The incoming WebSocket connection from Starlette.
    """
    connection_id = await connection_manager.connect(websocket)

    welcome_message: dict[str, Any] = {
        "type": "connection_established",
        "connection_id": connection_id,
        "server_time": datetime.now(UTC).isoformat(),
        "message": (
            "Connected to ARGUS real-time event stream. "
            "Phase 0: echo mode active."
        ),
        "active_connections": connection_manager.active_connection_count,
    }
    await connection_manager.send_personal_message(connection_id, welcome_message)

    try:
        while True:
            raw_data = await websocket.receive_text()

            logger.debug(
                "websocket_message_received",
                connection_id=connection_id,
                payload_length=len(raw_data),
            )

            # Phase 0: echo the message back with server metadata
            echo_message: dict[str, Any] = {
                "type": "echo",
                "connection_id": connection_id,
                "server_time": datetime.now(UTC).isoformat(),
                "received": raw_data,
            }
            await connection_manager.send_personal_message(connection_id, echo_message)

    except WebSocketDisconnect as exc:
        logger.info(
            "websocket_client_disconnected",
            connection_id=connection_id,
            code=exc.code,
            reason=exc.reason,
        )
        connection_manager.disconnect(connection_id)

    except Exception as exc:
        logger.error(
            "websocket_unexpected_error",
            connection_id=connection_id,
            error=str(exc),
            exc_info=True,
        )
        connection_manager.disconnect(connection_id)
        await websocket.close(code=1011)  # 1011 = Internal Error
