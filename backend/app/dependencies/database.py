"""
Database session dependency for FastAPI route handlers.

Re-exports the ``get_db_session`` async generator from
``app.database.session`` as the canonical FastAPI dependency.

This thin module exists to maintain the separation of concerns:
- ``app.database.session`` owns the engine and session factory lifecycle.
- ``app.dependencies.database`` is the FastAPI-facing injection point.

Route handlers should import from this module, not directly from
``app.database.session``, so that the injection point can be overridden
in tests (e.g. to use a test database with a transaction rollback).

Usage::

    from sqlalchemy.ext.asyncio import AsyncSession
    from fastapi import Depends
    from app.dependencies.database import get_db

    @router.get("/items")
    async def list_items(db: AsyncSession = Depends(get_db)) -> ...:
        ...
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields a request-scoped async database session.

    Delegates entirely to ``app.database.session.get_db_session``.  The
    session is committed on success and rolled back on any exception.

    Yields:
        AsyncSession: An active, transaction-scoped database session.
    """
    async for session in get_db_session():
        yield session
