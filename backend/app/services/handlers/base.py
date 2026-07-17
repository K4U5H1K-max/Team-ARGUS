"""
Abstract base class for all event handlers.

A handler receives a normalised ``IndustrialEvent`` and performs
source-specific post-processing. In Phase 1, handlers log the event and
return it unchanged. In future phases, handlers will trigger downstream
systems (Digital Twin updates, Risk Engine alerts, AI decision layer).

Handlers are the primary extension point between ingestion phases. Each
phase enriches the handler chain without modifying existing normaliser logic.

Extension guide:
1. Subclass ``BaseEventHandler`` in ``app/services/handlers/<source>.py``.
2. Implement ``handle()`` with phase-appropriate logic.
3. Register the handler in ``app/services/registry_setup.py``.
"""

from abc import ABC, abstractmethod

from app.schemas.events.base import IndustrialEvent


class BaseEventHandler(ABC):
    """
    Abstract base class that all source-specific event handlers must implement.

    Handlers are stateless within a single invocation. They receive a
    normalised ``IndustrialEvent``, perform processing, and return the event
    (possibly enriched with computed fields or updated metadata).

    The returned event is what gets persisted by the ingestion service.
    """

    @abstractmethod
    async def handle(self, event: IndustrialEvent) -> IndustrialEvent:
        """
        Process a normalised industrial event.

        Implementations must:
        - Never mutate the input event in-place. Use ``event.model_copy(update=...)``
          or ``event.with_status(...)`` helpers for modifications.
        - Return the event with ``status`` updated to ``EventStatus.ROUTED``.
        - Log all significant actions using structlog.
        - Raise ``RuntimeError`` only for unrecoverable, fatal conditions.
          Recoverable errors should be logged and the event returned with
          ``EventStatus.FAILED`` status.

        Args:
            event: A normalised ``IndustrialEvent`` from the normaliser stage.

        Returns:
            The processed event, ready for persistence.
        """
