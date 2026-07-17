"""
Dead Letter Queue (DLQ) Manager (Phase 8).

Catches events that fail processing across any of the 5 main event buses
and stores them securely for manual inspection or automated replay.
"""

import structlog
from typing import Any
from datetime import datetime, timezone

logger = structlog.get_logger(__name__)

class DeadLetterQueue:
    def __init__(self):
        # In production, this would be a specialized Redis stream or Postgres table
        self._dlq_store: list[dict[str, Any]] = []

    def push(self, bus_name: str, subscriber_name: str, event: Any, error: Exception) -> None:
        """Pushes a failed event to the Dead Letter Queue."""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "bus": bus_name,
            "subscriber": subscriber_name,
            "event_payload": str(event),
            "error_message": str(error)
        }
        self._dlq_store.append(entry)
        logger.error(
            "event_moved_to_dlq",
            bus=bus_name,
            subscriber=subscriber_name,
            error=str(error)
        )

    def get_dlq_stats(self) -> dict[str, int]:
        """Returns DLQ queue depth."""
        return {"total_failed_events": len(self._dlq_store)}

# Global Singleton
dlq_manager = DeadLetterQueue()
