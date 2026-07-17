"""
Database table initialisation for Phase 1 models.

This module provides ``create_all_tables()`` which is called during application
startup to ensure all registered SQLAlchemy models have corresponding tables
in the PostgreSQL database.

Design notes:
- ``checkfirst=True`` (the default for ``create_all``) means this is
  idempotent and safe to call on every startup — it only creates tables that
  do not yet exist.
- All models must be imported here to register themselves with ``Base.metadata``
  before ``create_all`` is called.  An unimported model will silently be skipped.
- Alembic migrations will replace this approach in a future phase for
  controlled schema evolution with downgrade paths.
"""

import structlog

from app.database.base import Base
from app.database.session import get_engine

# ---------------------------------------------------------------------------
# Import every ORM model to register it with Base.metadata.
# New models added in future phases must be added here.
# ---------------------------------------------------------------------------
import app.models.event  # noqa: F401

logger = structlog.get_logger(__name__)


async def create_all_tables() -> None:
    """
    Create all registered SQLAlchemy tables in the PostgreSQL database.

    Safe to call on every startup — tables that already exist are skipped.
    This function uses the engine initialised by ``init_db()`` and must
    therefore be called after ``init_db()`` completes.

    Raises:
        RuntimeError: If ``init_db()`` has not been called (engine is None).
        SQLAlchemyError: On any database-level schema creation failure.
    """
    engine = get_engine()

    logger.info(
        "database_schema_creating",
        tables=list(Base.metadata.tables.keys()),
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info(
        "database_schema_ready",
        table_count=len(Base.metadata.tables),
        tables=list(Base.metadata.tables.keys()),
    )


async def drop_all_tables() -> None:
    """
    Drop all registered SQLAlchemy tables from the PostgreSQL database.

    FOR TESTING AND DEVELOPMENT USE ONLY.  Never call this in production.
    Drops all tables managed by ARGUS in dependency-safe order.

    Raises:
        RuntimeError: If ``init_db()`` has not been called.
        SQLAlchemyError: On any database-level failure.
    """
    engine = get_engine()

    logger.warning(
        "database_schema_dropping",
        tables=list(Base.metadata.tables.keys()),
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    logger.warning("database_schema_dropped")
