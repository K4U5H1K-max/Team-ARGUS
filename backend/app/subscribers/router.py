"""
Event Router Subscriber.

Listens to the Event Bus and delegates the event to the legacy EventRouter.
This bridges the Event Bus architecture with the existing strategy-based
source handlers (e.g. SensorHandler, SCADAHandler).

This is a Priority 1, Non-Critical subscriber.
"""

from typing import Any

import structlog

from app.schemas.events.base import EventSource, IndustrialEvent
from app.services.event_bus import BaseSubscriber, EventContext
from app.services.event_router import EventRouter

logger = structlog.get_logger(__name__)


class RouterSubscriber(BaseSubscriber):
    """
    Subscribes to the Event Bus and routes events to source-specific handlers.
    """

    @property
    def name(self) -> str:
        return "event_router"

    @property
    def priority(self) -> int:
        return 1

    @property
    def is_critical(self) -> bool:
        return False

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> Any:
        """
        Pass the event to the EventRouter.

        Args:
            event: The normalised industrial event.
            context: Context containing the database AsyncSession.

        Returns:
            The optionally modified event from the handler.
        """
        log = logger.bind(
            event_id=str(event.event_id), 
            source=event.source.value,
            correlation_id=context.correlation_id,
        )
        log.debug("router_subscriber_dispatching")

        return await EventRouter.route(event)
