"""
Database Persistence Subscriber.

Listens to the Event Bus and handles storing the normalised event in the
PostgreSQL database. It also updates the event's status to PERSISTED.

This is a Priority 0, Critical subscriber. If this fails, the event bus aborts.
"""

from datetime import UTC, datetime
from typing import Any

import structlog

from app.repositories.event_repository import EventRepository
from app.schemas.events.base import EventSource, EventStatus, IndustrialEvent
from app.services.event_bus import BaseSubscriber, EventContext

logger = structlog.get_logger(__name__)


class DatabaseSubscriber(BaseSubscriber):
    """
    Subscribes to the Event Bus to persist events in the primary database.
    """

    @property
    def name(self) -> str:
        return "database_persistence"

    @property
    def priority(self) -> int:
        return 0

    @property
    def is_critical(self) -> bool:
        return True

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> Any:
        """
        Persist the event to PostgreSQL.

        Args:
            event: The normalised industrial event.
            context: Context containing the database AsyncSession.

        Returns:
            The persisted event with updated status and processed_at timestamps.
        """
        repository = EventRepository(context.session)
        
        log = logger.bind(
            event_id=str(event.event_id), 
            correlation_id=context.correlation_id,
        )
        log.debug("database_subscriber_starting")

        # Create the event record
        persisted_response = await repository.create(event)

        # Update status to PERSISTED
        processed_at = datetime.now(UTC)
        final_response = await repository.update_status(
            event_id=persisted_response.event_id,
            status=EventStatus.PERSISTED,
            processed_at=processed_at,
        )

        log.info(
            "database_subscriber_completed",
            status=EventStatus.PERSISTED.value,
            severity=persisted_response.severity.value,
        )

        return final_response or persisted_response
