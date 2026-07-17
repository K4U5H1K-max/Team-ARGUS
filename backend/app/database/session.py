"""
Async database session management for the ARGUS backend.

Provides:
- An ``AsyncEngine`` configured with connection pooling settings from
  ``app.core.config``.
- An ``AsyncSessionFactory`` for creating scoped database sessions.
- A ``get_db_session`` async generator for FastAPI dependency injection.
- ``init_db`` / ``close_db`` lifecycle functions called during startup and
  shutdown.

Design notes:
- All database I/O is performed asynchronously using ``asyncpg`` as the
  underlying PostgreSQL driver.
- Sessions are scoped per HTTP request — a fresh session is created at the
  start of each request and automatically closed (with rollback on error) at
  the end.
- Connection pooling is configured via ``NullPool`` in test environments and
  a sized pool in production to prevent connection exhaustion.
"""

import structlog
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

logger = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# Engine — module-level singleton, initialised in ``init_db()``
# ---------------------------------------------------------------------------
_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def _build_engine() -> AsyncEngine:
    """
    Construct the SQLAlchemy async engine with production-grade pool settings.

    The engine is configured once at startup and reused for the lifetime of
    the process.  Creating a new engine per request would exhaust the
    PostgreSQL connection limit.

    Returns:
        A configured ``AsyncEngine`` instance.
    """
    return create_async_engine(
        settings.database_url,
        # Connection pool configuration
        pool_size=settings.POSTGRES_POOL_SIZE,
        max_overflow=settings.POSTGRES_MAX_OVERFLOW,
        pool_timeout=settings.POSTGRES_POOL_TIMEOUT,
        pool_recycle=settings.POSTGRES_POOL_RECYCLE,
        # Validate connections before handing them to the application.
        # Prevents "server closed the connection unexpectedly" errors after
        # the database restarts or idle timeout elapses.
        pool_pre_ping=True,
        # Echo SQL statements when DEBUG is enabled (development only)
        echo=settings.DEBUG,
        # Connection arguments forwarded to asyncpg
        connect_args={
            "statement_cache_size": 0,  # Disable prepared statement caching
            "server_settings": {
                "application_name": settings.APP_NAME,
            },
        },
    )


async def init_db() -> None:
    """
    Initialise the database engine and session factory.

    Must be called once during application startup (inside the FastAPI
    ``lifespan`` context manager).  Verifies the connection is reachable
    before the application begins serving traffic.

    Raises:
        SQLAlchemyError: If the database is unreachable at startup.
    """
    global _engine, _session_factory

    logger.info("database_initialising", host=settings.POSTGRES_HOST, db=settings.POSTGRES_DB)

    _engine = _build_engine()
    _session_factory = async_sessionmaker(
        bind=_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )

    # Verify connectivity — fail fast if the database is unreachable
    async with _engine.connect() as conn:
        await conn.execute(_select_one())

    logger.info(
        "database_ready",
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        database=settings.POSTGRES_DB,
        pool_size=settings.POSTGRES_POOL_SIZE,
    )


def _select_one():  # type: ignore[return]
    """Return a minimal SQL expression to verify the database connection."""
    from sqlalchemy import text
    return text("SELECT 1")


async def close_db() -> None:
    """
    Dispose the database engine and release all pooled connections.

    Must be called during application shutdown (inside the FastAPI ``lifespan``
    context manager) to ensure clean teardown.
    """
    global _engine

    if _engine is not None:
        await _engine.dispose()
        logger.info("database_connections_closed")
        _engine = None


def get_engine() -> AsyncEngine:
    """
    Return the active database engine.

    Raises:
        RuntimeError: If ``init_db()`` has not been called.
    """
    if _engine is None:
        raise RuntimeError(
            "Database engine is not initialised. "
            "Ensure 'init_db()' is called during application startup."
        )
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """
    Return the active session factory.

    Raises:
        RuntimeError: If ``init_db()`` has not been called.
    """
    if _session_factory is None:
        raise RuntimeError(
            "Session factory is not initialised. "
            "Ensure 'init_db()' is called during application startup."
        )
    return _session_factory


async def get_db_session() -> AsyncSession:  # type: ignore[return]
    """
    FastAPI dependency that yields a scoped async database session.

    The session is automatically committed on successful request completion,
    and rolled back on any exception, ensuring transactional integrity across
    the full request lifecycle.

    Yields:
        AsyncSession: An active, transaction-scoped database session.

    Raises:
        RuntimeError: If the database has not been initialised.
        SQLAlchemyError: On any database-level failure.

    Example::

        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_db_session)):
            ...
    """
    factory = get_session_factory()

    async with factory() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError as exc:
            await session.rollback()
            logger.error(
                "database_session_error",
                error=str(exc),
                exc_info=True,
            )
            raise
        finally:
            await session.close()
