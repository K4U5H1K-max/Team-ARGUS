"""
SQLAlchemy declarative base and shared ORM mixins for ARGUS.

All ORM models in ``app.models`` must inherit from ``Base``.
The ``TimestampMixin`` provides automatic ``created_at`` / ``updated_at``
columns that should be applied to every persistent entity.

Design notes:
- ``mapped_column`` with ``MappedColumn`` typing is used throughout to satisfy
  SQLAlchemy 2.x's type-annotated declarative API.
- ``__abstract__ = True`` on mixins prevents SQLAlchemy from creating a
  dedicated table for the mixin itself.
- All timestamps are stored as ``TIMESTAMP WITH TIME ZONE`` (UTC) to avoid
  timezone-related data corruption in a globally distributed system.
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """
    Shared declarative base class for all ARGUS ORM models.

    All models in ``app.models`` must inherit from this class.  SQLAlchemy
    uses it to track the metadata registry (table definitions) needed for
    schema generation and migration.
    """


class UUIDMixin:
    """
    Mixin that provides a UUID primary key column.

    Uses PostgreSQL's native ``uuid`` type for efficient storage and indexing.
    The default is generated server-side via ``gen_random_uuid()`` so that IDs
    are available even before the Python application assigns them.
    """

    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
        index=True,
        comment="Universally unique identifier for this record.",
    )


class TimestampMixin:
    """
    Mixin that provides automatic ``created_at`` and ``updated_at`` columns.

    - ``created_at`` is set once at row insertion and never changes.
    - ``updated_at`` is set at insertion and updated automatically on every
      subsequent UPDATE statement via the ``onupdate`` trigger.

    Both columns store UTC timestamps with timezone information
    (``TIMESTAMP WITH TIME ZONE``).
    """

    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        comment="UTC timestamp of when this record was first created.",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        onupdate=lambda: datetime.now(UTC),
        comment="UTC timestamp of the last modification to this record.",
    )


class SoftDeleteMixin:
    """
    Mixin that provides soft-delete capability.

    Records are never physically removed from the database.  Instead,
    ``deleted_at`` is set to the current timestamp and queries filter on
    ``deleted_at IS NULL``.  This supports full audit trails and incident
    forensics — critical requirements for industrial safety systems.
    """

    __abstract__ = True

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        comment=(
            "UTC timestamp of when this record was soft-deleted. "
            "NULL means the record is active."
        ),
    )

    deleted_by: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        default=None,
        comment="Identifier of the user or system that soft-deleted this record.",
    )

    @property
    def is_deleted(self) -> bool:
        """Return ``True`` if this record has been soft-deleted."""
        return self.deleted_at is not None
