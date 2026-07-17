"""
Event Ingestion Service — orchestrates the full event ingestion pipeline.

This is the single entry point for all event ingestion. Route handlers call
this service; the service never calls route handlers.

Pipeline sequence per ingest call:
1. Record received_at timestamp.
2. Retrieve the normaliser for the source from EventRegistry.
3. Normalise the validated request → IndustrialEvent.
4. Route the normalised event via EventRouter → source handler.
5. Persist the routed event via EventRepository.
6. Update status to PERSISTED and set processed_at.
7. Return the EventResponse.

All processing is timed and logged.
"""

import uuid
from datetime import UTC, datetime
from math import ceil
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.event_repository import EventFilters, EventRepository
from app.schemas.events.base import (
    EventResponse,
    EventSeverity,
    EventSource,
    EventStatus,
    IndustrialEvent,
)
from app.services.event_registry import EventRegistry
from app.services.event_router import EventRouter

logger = structlog.get_logger(__name__)


class EventIngestionService:
    """
    Orchestrates the complete event ingestion pipeline for ARGUS.

    This service is stateless between calls. A new instance is created per
    request via FastAPI dependency injection. It coordinates the normaliser,
    router, and repository to process a single inbound event.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repository = EventRepository(session)

    async def ingest_event(
        self,
        request: Any,
        source: EventSource,
    ) -> EventResponse:
        """
        Run the complete ingestion pipeline for a single event.

        Args:
            request: A validated Pydantic source-specific request model
                     (e.g. ``SensorEventRequest``, ``SCADAEventRequest``).
            source: The ``EventSource`` enum member identifying the source type.

        Returns:
            An ``EventResponse`` representing the persisted event.

        Raises:
            ValueError: If the source has no registered normaliser or handler.
            SQLAlchemyError: On database persistence failure.
        """
        received_at = datetime.now(UTC)
        pipeline_start = datetime.now(UTC)

        log = logger.bind(
            source=source.value,
            plant_id=getattr(request, "plant_id", None),
            zone_id=getattr(request, "zone_id", None),
        )

        log.info("event_ingestion_started", received_at=received_at.isoformat())

        # -----------------------------------------------------------------
        # Stage 1: Normalise
        # -----------------------------------------------------------------
        normaliser = EventRegistry.get_normaliser(source)
        event: IndustrialEvent = normaliser.normalize(request, received_at)

        log = log.bind(event_id=str(event.event_id), event_type=event.event_type)
        log.debug("event_normalised", severity=event.severity.value)

        # -----------------------------------------------------------------
        # Stage 2: Route
        # -----------------------------------------------------------------
        routed_event: IndustrialEvent = await EventRouter.route(event)

        log.debug("event_routed", status=routed_event.status.value)

        # -----------------------------------------------------------------
        # Stage 3: Persist
        # -----------------------------------------------------------------
        persisted_response: EventResponse = await self._repository.create(routed_event)

        log.debug("event_db_written")

        # -----------------------------------------------------------------
        # Stage 4: Mark PERSISTED with processing timestamp
        # -----------------------------------------------------------------
        processed_at = datetime.now(UTC)
        final_response = await self._repository.update_status(
            event_id=persisted_response.event_id,
            status=EventStatus.PERSISTED,
            processed_at=processed_at,
        )

        latency_ms = (
            (datetime.now(UTC) - pipeline_start).total_seconds() * 1000
        )

        log.info(
            "event_ingestion_complete",
            status=EventStatus.PERSISTED.value,
            severity=persisted_response.severity.value,
            latency_ms=round(latency_ms, 2),
        )

        return final_response or persisted_response

    async def get_event(self, event_id: uuid.UUID) -> EventResponse | None:
        """
        Retrieve a single event by its UUID.

        Args:
            event_id: The UUID of the event to retrieve.

        Returns:
            An ``EventResponse`` if found, ``None`` if not found.
        """
        log = logger.bind(event_id=str(event_id))
        log.debug("event_fetch_started")

        response = await self._repository.get_by_event_id(event_id)

        if response is None:
            log.debug("event_not_found")
        else:
            log.debug("event_fetched", source=response.source.value)

        return response

    async def list_events(
        self,
        source: EventSource | None = None,
        event_type: str | None = None,
        plant_id: str | None = None,
        zone_id: str | None = None,
        from_timestamp: datetime | None = None,
        to_timestamp: datetime | None = None,
        status: EventStatus | None = None,
        severity: EventSeverity | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict[str, Any]:
        """
        List events with optional filtering and pagination.

        Args:
            source: Filter by event source.
            event_type: Filter by event type string.
            plant_id: Filter by plant identifier.
            zone_id: Filter by zone identifier.
            from_timestamp: Include only events at or after this timestamp.
            to_timestamp: Include only events at or before this timestamp.
            status: Filter by pipeline processing status.
            severity: Filter by severity level.
            limit: Maximum number of results per page (1–200).
            offset: Number of records to skip.

        Returns:
            A dict with keys: ``items``, ``total``, ``page``, ``page_size``,
            ``total_pages``.
        """
        filters = EventFilters(
            source=source,
            event_type=event_type,
            plant_id=plant_id,
            zone_id=zone_id,
            from_timestamp=from_timestamp,
            to_timestamp=to_timestamp,
            status=status,
            severity=severity,
            limit=min(max(1, limit), 200),
            offset=max(0, offset),
        )

        logger.debug(
            "event_list_query",
            source=source.value if source else None,
            event_type=event_type,
            plant_id=plant_id,
            zone_id=zone_id,
            limit=filters.limit,
            offset=filters.offset,
        )

        items, total = await self._repository.list_events(filters)

        page = (filters.offset // filters.limit) + 1
        total_pages = ceil(total / filters.limit) if filters.limit > 0 else 0

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": filters.limit,
            "total_pages": total_pages,
        }
