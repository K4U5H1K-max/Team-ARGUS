"""
Pytest configuration and shared fixtures for the ARGUS backend test suite.

This module provides:
- An async-compatible HTTP test client using ``httpx.AsyncClient``.
- Database session fixtures using an isolated test transaction that rolls
  back after each test (no persistent test data).
- A Redis mock / in-memory fixture for tests that do not require a live Redis.
- Environment variable overrides to prevent tests from requiring a live
  database or Redis (can be overridden per-test when integration tests are needed).

Testing strategy:
- Unit tests: Mock all infrastructure dependencies.
- Integration tests: Require live Docker services (run via ``docker compose``).
- The fixtures here default to unit-test mode.  Add ``@pytest.mark.integration``
  to tests that require live infrastructure.
"""

import asyncio
from collections.abc import AsyncGenerator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient


# ---------------------------------------------------------------------------
# Override settings BEFORE the app module is imported so that the lru_cache
# singleton is constructed with test values.
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def override_settings() -> Any:
    """
    Override sensitive settings for the entire test session.

    Patches the Settings class to return test-safe values without requiring
    a live database or Redis, and without needing a real secret key.
    """
    with patch.dict(
        "os.environ",
        {
            "POSTGRES_PASSWORD": "test_password",
            "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation_32chars",
            "ENVIRONMENT": "development",
            "LOG_FORMAT": "console",
            "LOG_LEVEL": "DEBUG",
        },
    ):
        yield


# ---------------------------------------------------------------------------
# Application fixture — imports app AFTER settings are overridden
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session")
async def app_instance() -> Any:
    """
    Create the FastAPI application instance for testing.

    Imports the app after settings override to ensure the lru_cache'd
    Settings singleton uses test values.

    Returns:
        The configured FastAPI application.
    """
    # Patch database and Redis initialisation so tests don't require live infra
    with (
        patch("app.database.session.init_db", new_callable=AsyncMock),
        patch("app.database.session.close_db", new_callable=AsyncMock),
        patch("app.utils.redis_client.RedisClient.connect", new_callable=AsyncMock),
        patch("app.utils.redis_client.RedisClient.disconnect", new_callable=AsyncMock),
    ):
        from main import create_application
        return create_application()


@pytest_asyncio.fixture
async def client(app_instance: Any) -> AsyncGenerator[AsyncClient, None]:
    """
    Async HTTP test client backed by the test application instance.

    Uses ``httpx.AsyncClient`` with ``ASGITransport`` to send requests
    directly to the ASGI application without starting an HTTP server.

    Yields:
        An ``AsyncClient`` instance with the base URL set to ``http://test``.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app_instance),
        base_url="http://test",
    ) as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# Database session mock fixture
# ---------------------------------------------------------------------------
@pytest.fixture
def mock_db_session() -> MagicMock:
    """
    Return a MagicMock that simulates an async database session.

    Use this fixture in unit tests for services and repositories to avoid
    hitting the database.

    Returns:
        A MagicMock configured to behave like an ``AsyncSession``.
    """
    session = MagicMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    session.add = MagicMock()
    session.refresh = AsyncMock()
    return session


# ---------------------------------------------------------------------------
# Redis mock fixture
# ---------------------------------------------------------------------------
@pytest.fixture
def mock_redis_client() -> MagicMock:
    """
    Return a MagicMock that simulates an async Redis client.

    Use this fixture in unit tests for services that use Redis caching
    or pub/sub.

    Returns:
        A MagicMock configured to behave like a ``redis.asyncio.Redis`` client.
    """
    redis = MagicMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)
    redis.exists = AsyncMock(return_value=0)
    redis.ping = AsyncMock(return_value=True)
    redis.info = AsyncMock(return_value={})
    redis.publish = AsyncMock(return_value=0)
    return redis
