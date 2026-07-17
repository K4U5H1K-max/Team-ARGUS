"""
Event Router — dispatches normalised events to their source-specific handlers.

Uses the Strategy pattern. Each event source has exactly one registered handler.
The router delegates to the handler without any conditional branching on source type.

New event sources are registered by calling ``EventRouter.register_handler()``
in ``app/services/registry_setup.py``. No modification to this module is
required to add a new handler.

Design pattern: Strategy (via registry lookup instead of if-else chains).
"""

import structlog

from app.schemas.events.base import EventSource, IndustrialEvent
from app.services.handlers.base import BaseEventHandler

logger = structlog.get_logger(__name__)


class EventRouter:
    """
    Routes normalised industrial events to their registered source handlers.

    The router is a thin dispatch layer — it holds no business logic.
    All processing logic lives in the concrete ``BaseEventHandler`` subclasses.

    Usage::

        routed_event = await EventRouter.route(event)
    """

    _handlers: dict[EventSource, type[BaseEventHandler]] = {}

    @classmethod
    def register_handler(
        cls,
        source: EventSource,
        handler_class: type[BaseEventHandler],
    ) -> None:
        """
        Register a handler class for an event source.

        Args:
            source: The ``EventSource`` enum member to register.
            handler_class: The handler class (not instance) for this source.
        """
        cls._handlers[source] = handler_class

        logger.debug(
            "event_handler_registered",
            source=source.value,
            handler=handler_class.__name__,
        )

    @classmethod
    async def route(cls, event: IndustrialEvent) -> IndustrialEvent:
        """
        Dispatch a normalised event to its registered handler.

        Args:
            event: A normalised ``IndustrialEvent`` from the normalisation stage.

        Returns:
            The processed ``IndustrialEvent`` returned by the handler.

        Raises:
            ValueError: If no handler is registered for the event's source.
        """
        handler_class = cls._handlers.get(event.source)
        if handler_class is None:
            raise ValueError(
                f"No handler registered for source '{event.source.value}'. "
                f"Registered sources: {[s.value for s in cls._handlers]}"
            )

        handler: BaseEventHandler = handler_class()

        logger.debug(
            "event_routing",
            event_id=str(event.event_id),
            source=event.source.value,
            event_type=event.event_type,
            handler=handler_class.__name__,
        )

        return await handler.handle(event)

    @classmethod
    def registered_sources(cls) -> list[EventSource]:
        """Return all sources that have a registered handler."""
        return list(cls._handlers.keys())

    @classmethod
    def is_registered(cls, source: EventSource) -> bool:
        """Return True if the source has a registered handler."""
        return source in cls._handlers
