"""
Abstract base class for all event normalisers.

A normaliser is a stateless, source-specific transformer that converts a
validated source-specific request object into the canonical ``IndustrialEvent``
schema.

Normalisers are registered with the ``EventRegistry`` by source type and are
instantiated on demand per ingestion request (no shared mutable state).

Extension guide:
1. Create a new module in ``app/services/normalizers/``.
2. Subclass ``BaseNormalizer`` and implement ``normalize()``.
3. Register the new normaliser in ``app/services/registry_setup.py``.
"""

from abc import ABC, abstractmethod
from datetime import UTC, datetime
from typing import Any

from app.schemas.events.base import IndustrialEvent


class BaseNormalizer(ABC):
    """
    Abstract base class that all source-specific normalisers must implement.

    Normalisers are stateless — they hold no instance state and are safe
    to instantiate and discard per request without resource leaks.

    The single method ``normalize()`` accepts a validated source-specific
    request object and returns a canonical ``IndustrialEvent``.
    """

    @abstractmethod
    def normalize(self, request: Any, received_at: datetime) -> IndustrialEvent:
        """
        Convert a validated source request into a canonical IndustrialEvent.

        Implementations must:
        - Assign a new ``event_id`` (UUID4).
        - Set ``source`` to the appropriate ``EventSource`` enum member.
        - Derive ``severity`` from the payload content (not accept it from
          the caller — severity is a derived property of the data).
        - Serialise the source-specific payload to a plain ``dict`` suitable
          for JSONB storage.
        - Set ``status`` to ``EventStatus.NORMALIZED``.
        - Propagate ``plant_id``, ``zone_id``, ``timestamp``, and
          ``event_metadata`` from the source request unchanged.

        Args:
            request: A validated Pydantic model instance from
                     ``app.schemas.events.<source>``.
            received_at: UTC timestamp of when ARGUS received the raw request.

        Returns:
            A fully populated ``IndustrialEvent`` instance.
        """

    @staticmethod
    def now_utc() -> datetime:
        """Return the current UTC time as a timezone-aware datetime."""
        return datetime.now(UTC)
