"""
Core Industrial Event Bus implementation.

This is the architectural checkpoint for ARGUS. The interfaces defined in this
module (`IndustrialEventBus`, `BaseSubscriber`, `EventContext`, `PublishResult`)
are FROZEN. From Phase 2 onward, all new downstream systems (Digital Twin, Risk
Engine, Knowledge Graph, etc.) must integrate solely by implementing a new
`BaseSubscriber` and registering it here, without modifying ingestion logic.
"""

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.events.base import EventSource, IndustrialEvent

logger = structlog.get_logger(__name__)


@dataclass
class EventContext:
    """
    Immutable context passed to every subscriber during event publishing.
    
    Contains database sessions and tracing metadata required for processing.
    """
    session: AsyncSession
    correlation_id: str


@dataclass
class PublishResult:
    """
    Aggregate result of a publish operation across all subscribers.
    """
    final_event: IndustrialEvent
    successful_subscribers: list[str]
    failed_subscribers: list[str]
    errors: list[Exception]


class BaseSubscriber(ABC):
    """
    Frozen abstract base class for all ARGUS Event Bus subscribers.
    
    Attributes:
        priority: Processing order (lower integer = executed earlier).
                  Priority 0 = Database persistence (critical).
                  Priority 1 = Standard downstream routing.
                  Priority 2+ = Background AI/Analytics.
        is_critical: If True, failure of this subscriber aborts the entire 
                     publish operation and raises the exception up the stack.
        supported_sources: If defined, the subscriber only receives events 
                           from these sources. If None, it receives all events.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for the subscriber."""
        pass

    @property
    def priority(self) -> int:
        """Execution priority (default 10)."""
        return 10

    @property
    def is_critical(self) -> bool:
        """Whether failure should abort the pipeline (default False)."""
        return False

    @property
    def supported_sources(self) -> set[EventSource] | None:
        """Which event sources this subscriber supports (None = all)."""
        return None

    @abstractmethod
    async def process(self, event: IndustrialEvent, context: EventContext) -> IndustrialEvent | None:
        """
        Process an industrial event.

        Args:
            event: The normalised industrial event.
            context: The immutable event context (e.g. session, tracing).

        Returns:
            Optionally return a modified IndustrialEvent (e.g., if a critical
            subscriber like Database updates the pipeline status).
        """
        pass


class IndustrialEventBus:
    """
    Synchronous internal event bus for ARGUS.
    
    Executes subscribers sequentially by priority group. Within a priority group,
    subscribers are executed concurrently. Isolates exceptions for non-critical
    subscribers, but fails fast if a critical subscriber throws an error.
    """

    _subscribers: list[BaseSubscriber] = []

    @classmethod
    def subscribe(cls, subscriber: BaseSubscriber) -> None:
        """Register a new subscriber to the event bus."""
        # Insert while maintaining priority order
        cls._subscribers.append(subscriber)
        cls._subscribers.sort(key=lambda s: s.priority)
        logger.debug(
            "event_bus_subscriber_added",
            subscriber=subscriber.name,
            priority=subscriber.priority,
            critical=subscriber.is_critical,
        )

    @classmethod
    def clear_subscribers(cls) -> None:
        """Remove all registered subscribers (useful for testing)."""
        cls._subscribers.clear()

    @classmethod
    async def publish(cls, event: IndustrialEvent, context: EventContext) -> PublishResult:
        """
        Publish an event to all interested subscribers.

        Args:
            event: The event to publish.
            context: The contextual data for the operation.

        Returns:
            A PublishResult containing the final event state and operation summary.
            
        Raises:
            Exception: If any subscriber marked as `is_critical=True` fails.
        """
        log = logger.bind(
            event_id=str(event.event_id),
            source=event.source.value,
            correlation_id=context.correlation_id,
        )

        final_event = event
        successes: list[str] = []
        failures: list[str] = []
        errors: list[Exception] = []

        # Group subscribers by priority
        groups: dict[int, list[BaseSubscriber]] = {}
        for sub in cls._subscribers:
            # Filter by supported sources
            if sub.supported_sources is not None and event.source not in sub.supported_sources:
                continue
            groups.setdefault(sub.priority, []).append(sub)

        # Execute priority groups sequentially
        for priority in sorted(groups.keys()):
            subs = groups[priority]
            log.debug("event_bus_executing_group", priority=priority, count=len(subs))
            
            # Execute all subscribers in this priority group concurrently
            tasks = [sub.process(final_event, context) for sub in subs]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for sub, result in zip(subs, results, strict=True):
                if isinstance(result, Exception):
                    log.error(
                        "event_bus_subscriber_failed",
                        subscriber=sub.name,
                        priority=sub.priority,
                        critical=sub.is_critical,
                        error=str(result),
                    )
                    failures.append(sub.name)
                    errors.append(result)
                    
                    if sub.is_critical:
                        # Fail fast and abort publish
                        raise result
                else:
                    successes.append(sub.name)
                    if isinstance(result, IndustrialEvent) or hasattr(result, "event_id"):
                        # E.g. EventResponse returned by DatabaseSubscriber
                        final_event = result

        log.info(
            "event_bus_publish_completed",
            success_count=len(successes),
            failure_count=len(failures),
        )

        return PublishResult(
            final_event=final_event,
            successful_subscribers=successes,
            failed_subscribers=failures,
            errors=errors,
        )
