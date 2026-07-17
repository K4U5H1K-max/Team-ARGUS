"""
Event Repository — all database access logic for industrial events.

Follows the Repository pattern. This is the ONLY module that interacts
with the ``IndustrialEventModel`` ORM model directly. Services and API
routes never access the ORM model directly.

All methods are async and accept an ``AsyncSession`` injected by the
FastAPI dependency layer.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import structlog
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import IndustrialEventModel
from app.schemas.events.base import (
    EventResponse,
    EventSeverity,
    EventSource,
    EventStatus,
    IndustrialEvent,
)

logger = structlog.get_logger(__name__)


@dataclass
class EventFilters:
    """
    Filter criteria for querying industrial events.

    All fields are optional. When a field is ``None``, it is not applied
    as a filter condition. The ``limit`` and ``offset`` fields control
    pagination.
    """

    source: EventSource | None = None
    event_type: str | None = None
    plant_id: str | None = None
    zone_id: str | None = None
    from_timestamp: datetime | None = None
    to_timestamp: datetime | None = None
    status: EventStatus | None = None
    severity: EventSeverity | None = None
    limit: int = 50
    offset: int = 0
    order_by: str = "timestamp"
    order_desc: bool = True


class EventRepository:
    """
    Data access layer for industrial events.

    All methods operate on the ``industrial_events`` table via the SQLAlchemy
    ORM. The session is provided by the caller (injected by FastAPI dependency).

    Methods return domain-level objects (``EventResponse``) rather than ORM
    models to prevent layer leakage.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, event: IndustrialEvent) -> EventResponse:
        """
        Persist a normalised IndustrialEvent to the database.

        Args:
            event: The canonical ``IndustrialEvent`` to persist.

        Returns:
            An ``EventResponse`` constructed from the persisted ORM record.

        Raises:
            SQLAlchemyError: On any database-level failure.
        """
        model = IndustrialEventModel(
            event_id=event.event_id,
            source=event.source.value,
            event_type=event.event_type,
            plant_id=event.plant_id,
            zone_id=event.zone_id,
            timestamp=event.timestamp,
            received_at=event.received_at,
            processed_at=event.processed_at,
            payload=event.payload,
            event_metadata=event.event_metadata,
            status=event.status.value,
            severity=event.severity.value,
            raw_source_id=event.raw_source_id,
        )

        self._session.add(model)
        await self._session.flush()  # Write to DB within the current transaction

        logger.debug(
            "event_persisted",
            event_id=str(model.event_id),
            source=model.source,
            event_type=model.event_type,
        )

        return self._to_response(model)

    async def get_by_event_id(self, event_id: uuid.UUID) -> EventResponse | None:
        """
        Retrieve a single event by its UUID.

        Args:
            event_id: The event's business UUID.

        Returns:
            An ``EventResponse`` if found, ``None`` if not found.
        """
        stmt = select(IndustrialEventModel).where(
            IndustrialEventModel.event_id == event_id
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_response(model)

    async def list_events(
        self, filters: EventFilters
    ) -> tuple[list[EventResponse], int]:
        """
        Query events with optional filtering and pagination.

        Args:
            filters: An ``EventFilters`` dataclass with optional filter criteria.

        Returns:
            A tuple of ``(items, total_count)`` where ``items`` is the
            paginated page and ``total_count`` is the unpaginated count.
        """
        base_conditions = self._build_conditions(filters)

        # Count query
        count_stmt = select(func.count(IndustrialEventModel.event_id)).where(
            *base_conditions
        )
        count_result = await self._session.execute(count_stmt)
        total = count_result.scalar_one()

        # Data query with pagination
        data_stmt = (
            select(IndustrialEventModel)
            .where(*base_conditions)
            .limit(filters.limit)
            .offset(filters.offset)
        )

        # Apply ordering
        order_column = getattr(
            IndustrialEventModel, filters.order_by, IndustrialEventModel.timestamp
        )
        if filters.order_desc:
            data_stmt = data_stmt.order_by(order_column.desc())
        else:
            data_stmt = data_stmt.order_by(order_column.asc())

        result = await self._session.execute(data_stmt)
        models = result.scalars().all()

        return [self._to_response(m) for m in models], total

    async def update_status(
        self,
        event_id: uuid.UUID,
        status: EventStatus,
        processed_at: datetime | None = None,
    ) -> EventResponse | None:
        """
        Update the pipeline status of a persisted event.

        Used by the ingestion service to mark events as PERSISTED after the
        full pipeline completes.

        Args:
            event_id: UUID of the event to update.
            status: The new ``EventStatus`` value.
            processed_at: Optional processing completion timestamp.

        Returns:
            The updated ``EventResponse``, or ``None`` if event not found.
        """
        values: dict[str, Any] = {"status": status.value}
        if processed_at is not None:
            values["processed_at"] = processed_at

        stmt = (
            update(IndustrialEventModel)
            .where(IndustrialEventModel.event_id == event_id)
            .values(**values)
            .returning(IndustrialEventModel)
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_response(model)

    @staticmethod
    def _build_conditions(filters: EventFilters) -> list[Any]:
        """
        Build a list of SQLAlchemy WHERE conditions from an ``EventFilters`` object.

        Args:
            filters: The filter criteria.

        Returns:
            A list of SQLAlchemy column expression conditions.
        """
        conditions: list[Any] = []

        if filters.source is not None:
            conditions.append(
                IndustrialEventModel.source == filters.source.value
            )
        if filters.event_type is not None:
            conditions.append(
                IndustrialEventModel.event_type == filters.event_type
            )
        if filters.plant_id is not None:
            conditions.append(
                IndustrialEventModel.plant_id == filters.plant_id
            )
        if filters.zone_id is not None:
            conditions.append(
                IndustrialEventModel.zone_id == filters.zone_id
            )
        if filters.from_timestamp is not None:
            conditions.append(
                IndustrialEventModel.timestamp >= filters.from_timestamp
            )
        if filters.to_timestamp is not None:
            conditions.append(
                IndustrialEventModel.timestamp <= filters.to_timestamp
            )
        if filters.status is not None:
            conditions.append(
                IndustrialEventModel.status == filters.status.value
            )
        if filters.severity is not None:
            conditions.append(
                IndustrialEventModel.severity == filters.severity.value
            )

        return conditions

    @staticmethod
    def _to_response(model: IndustrialEventModel) -> EventResponse:
        """
        Convert an ORM model to an ``EventResponse`` schema.

        Args:
            model: The SQLAlchemy ORM instance.

        Returns:
            A Pydantic ``EventResponse`` schema suitable for API serialisation.
        """
        return EventResponse(
            event_id=model.event_id,
            source=EventSource(model.source),
            event_type=model.event_type,
            plant_id=model.plant_id,
            zone_id=model.zone_id,
            timestamp=model.timestamp,
            received_at=model.received_at,
            processed_at=model.processed_at,
            payload=model.payload,
            event_metadata=model.event_metadata,
            status=EventStatus(model.status),
            severity=EventSeverity(model.severity),
            raw_source_id=model.raw_source_id,
            created_at=model.created_at,
        )
