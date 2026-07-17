"""
Redis client singleton for the ARGUS backend.

Provides a single, shared ``redis.asyncio.Redis`` connection pool that is
initialised during application startup and reused across all requests.

Design notes:
- A single connection pool per process is the correct pattern for async
  Redis clients.  Creating a new connection per request would exhaust the
  Redis ``maxclients`` limit.
- The ``RedisClient`` class manages lifecycle (connect/disconnect) and
  exposes a ``health_check()`` method used by the ``/health/redis`` endpoint.
- The module-level ``redis_client`` instance is the shared singleton.
  Route handlers access it via the ``get_redis`` FastAPI dependency in
  ``app.dependencies.redis``.
"""

import structlog
from redis.asyncio import Redis
from redis.asyncio.connection import ConnectionPool
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import ResponseError, TimeoutError as RedisTimeoutError

from app.core.config import settings

logger = structlog.get_logger(__name__)


class RedisClient:
    """
    Async Redis client wrapper with lifecycle management and health checking.

    Attributes:
        _pool: The underlying ``ConnectionPool`` shared across all operations.
        _client: The ``Redis`` instance bound to the pool.
    """

    def __init__(self) -> None:
        self._pool: ConnectionPool | None = None
        self._client: Redis | None = None

    async def connect(self) -> None:
        """
        Initialise the Redis connection pool and verify connectivity.

        Creates a ``ConnectionPool`` from the URL constructed in
        ``settings.redis_url``.  The pool is bounded by
        ``settings.REDIS_MAX_CONNECTIONS`` to prevent overwhelming the Redis
        server.

        Raises:
            RedisConnectionError: If the Redis server is unreachable.
            RuntimeError: If ``connect()`` is called while already connected.
        """
        if self._client is not None:
            logger.warning("redis_already_connected")
            return

        logger.info(
            "redis_connecting",
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
        )

        self._pool = ConnectionPool.from_url(
            settings.redis_url,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
            socket_timeout=settings.REDIS_SOCKET_TIMEOUT,
            socket_connect_timeout=settings.REDIS_SOCKET_CONNECT_TIMEOUT,
            decode_responses=True,
        )

        self._client = Redis(connection_pool=self._pool)

        # Verify the connection is reachable before accepting traffic
        await self._client.ping()

        logger.info(
            "redis_connected",
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
        )

    async def disconnect(self) -> None:
        """
        Close all pooled Redis connections and release resources.

        Must be called during application shutdown to ensure clean teardown.
        """
        if self._client is not None:
            await self._client.aclose()
            self._client = None

        if self._pool is not None:
            await self._pool.aclose()
            self._pool = None

        logger.info("redis_disconnected")

    def get_client(self) -> Redis:
        """
        Return the active Redis client instance.

        Returns:
            Redis: The connected async Redis client.

        Raises:
            RuntimeError: If ``connect()`` has not been called.
        """
        if self._client is None:
            raise RuntimeError(
                "Redis client is not connected. "
                "Ensure 'redis_client.connect()' is called during application startup."
            )
        return self._client

    async def health_check(self) -> dict[str, object]:
        """
        Perform a connectivity and latency health check against Redis.

        Sends a PING command and measures round-trip latency.  Also retrieves
        basic server information (Redis version, connected clients, used memory).

        Returns:
            A dict with keys:
            - ``status``: ``"healthy"`` or ``"unhealthy"``
            - ``latency_ms``: round-trip time in milliseconds (float)
            - ``version``: Redis server version string
            - ``used_memory_human``: human-readable memory usage
            - ``connected_clients``: number of connected clients

        Raises:
            Does not raise — all exceptions are caught and reflected in
            ``status: "unhealthy"``.
        """
        import time

        client = self.get_client()
        try:
            start = time.perf_counter()
            await client.ping()
            latency_ms = round((time.perf_counter() - start) * 1000, 2)

            info: dict = await client.info("server")
            memory_info: dict = await client.info("memory")
            clients_info: dict = await client.info("clients")

            return {
                "status": "healthy",
                "latency_ms": latency_ms,
                "version": info.get("redis_version", "unknown"),
                "used_memory_human": memory_info.get("used_memory_human", "unknown"),
                "connected_clients": clients_info.get("connected_clients", -1),
            }

        except (RedisConnectionError, RedisTimeoutError, ResponseError) as exc:
            logger.error("redis_health_check_failed", error=str(exc))
            return {
                "status": "unhealthy",
                "error": str(exc),
            }


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
redis_client: RedisClient = RedisClient()
