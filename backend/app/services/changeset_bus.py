"""
ChangeSet Event Bus.

An internal event router that distributes DigitalTwinChangeSets to downstream
consumers (Geospatial Intelligence, WebSockets, Risk Engine). This isolates 
the Digital Twin core from its consumers.
"""

import abc
import asyncio
from typing import Any

import structlog

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet

logger = structlog.get_logger(__name__)


class ChangeSetSubscriber(abc.ABC):
    """
    Base protocol for any subsystem that consumes Digital Twin ChangeSets.
    """

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Name of the subscriber for logging and debugging."""
        pass

    @abc.abstractmethod
    async def process_changeset(self, changeset: DigitalTwinChangeSet) -> None:
        """Process an incoming ChangeSet."""
        pass


class _ChangeSetBus:
    """
    Distributes ChangeSets to all registered subscribers concurrently.
    """

    def __init__(self) -> None:
        self._subscribers: list[ChangeSetSubscriber] = []

    def subscribe(self, subscriber: ChangeSetSubscriber) -> None:
        """Register a new consumer for ChangeSets."""
        if not any(sub.name == subscriber.name for sub in self._subscribers):
            self._subscribers.append(subscriber)
            logger.info("changeset_subscriber_registered", subscriber=subscriber.name)

    async def publish(self, changeset: DigitalTwinChangeSet) -> None:
        """
        Publish the ChangeSet to all registered subscribers.
        Executed concurrently to prevent slow consumers from blocking the pipeline.
        """
        if not self._subscribers:
            return

        logger.debug(
            "changeset_publishing",
            changeset_id=changeset.changeset_id,
            subscriber_count=len(self._subscribers)
        )

        async def _safe_process(sub: ChangeSetSubscriber) -> None:
            try:
                await sub.process_changeset(changeset)
            except Exception as e:
                logger.error(
                    "changeset_subscriber_failed",
                    subscriber=sub.name,
                    changeset_id=changeset.changeset_id,
                    error=str(e),
                )

        tasks = [_safe_process(sub) for sub in self._subscribers]
        await asyncio.gather(*tasks)


# Singleton
ChangeSetBus = _ChangeSetBus()
