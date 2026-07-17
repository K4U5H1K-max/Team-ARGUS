"""
Redis client dependency for FastAPI route handlers.

Provides a ``get_redis`` dependency that returns the shared ``Redis`` client
instance from the application-level singleton in ``app.utils.redis_client``.

The Redis client is a connection pool — obtaining it via this dependency does
NOT create a new connection per request.  It returns a reference to the same
shared pool initialised during application startup.

Usage::

    from redis.asyncio import Redis
    from fastapi import Depends
    from app.dependencies.redis import get_redis

    @router.get("/cached-data")
    async def get_cached(redis: Redis = Depends(get_redis)) -> ...:
        value = await redis.get("some:key")
        ...
"""

from redis.asyncio import Redis

from app.utils.redis_client import redis_client


async def get_redis() -> Redis:
    """
    FastAPI dependency that returns the shared async Redis client.

    Returns:
        Redis: The active async Redis client backed by the connection pool.

    Raises:
        RuntimeError: If the Redis client has not been connected during
                      application startup (``redis_client.connect()``).
    """
    return redis_client.get_client()
