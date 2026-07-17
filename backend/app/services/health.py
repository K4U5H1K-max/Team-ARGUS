"""
Health check service for the ARGUS backend.

Contains the business logic for each health check endpoint.  Routes should
never perform direct infrastructure checks — they delegate to this service.

Responsibilities:
- Probe the PostgreSQL database connection and measure latency.
- Probe the Redis cache connection and measure latency.
- Collect host system resource metrics via ``psutil``.
- Aggregate individual component statuses into a single overall status.

Design notes:
- All methods are ``async`` and use non-blocking I/O for database and Redis
  checks to avoid blocking the event loop.
- ``psutil`` calls are synchronous (they read from ``/proc`` on Linux) but
  are fast enough that running them in the async event loop is acceptable.
  For production workloads with very high health check frequency, these
  could be offloaded to a thread pool via ``asyncio.to_thread``.
"""

import time
from datetime import UTC, datetime

import psutil
import structlog
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.database.session import get_engine
from app.schemas.health import (
    DatabaseHealthResponse,
    HealthCheckResponse,
    HealthStatus,
    RedisHealthResponse,
    SystemHealthResponse,
)
from app.utils.redis_client import redis_client

logger = structlog.get_logger(__name__)

# Module-level process start time used to calculate uptime
_process_start_time: float = time.time()


class HealthService:
    """
    Service class encapsulating all health check logic.

    Instantiated as a singleton and injected into route handlers (or used
    directly in the health route module).
    """

    async def check_database(self) -> DatabaseHealthResponse:
        """
        Verify the PostgreSQL database connection and measure query latency.

        Executes a lightweight ``SELECT 1`` statement and measures the
        round-trip time.  Also inspects the connection pool for utilisation
        metrics.

        Returns:
            ``DatabaseHealthResponse`` with status, latency, and pool metrics.
        """
        try:
            engine = get_engine()
            start = time.perf_counter()

            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))

            latency_ms = round((time.perf_counter() - start) * 1000, 2)

            pool = engine.pool
            checked_out = pool.checkedout() if hasattr(pool, "checkedout") else None

            logger.debug("db_health_check_passed", latency_ms=latency_ms)

            return DatabaseHealthResponse(
                status=HealthStatus.HEALTHY,
                latency_ms=latency_ms,
                pool_size=settings.POSTGRES_POOL_SIZE,
                checked_out_connections=checked_out,
            )

        except (SQLAlchemyError, RuntimeError) as exc:
            logger.error("db_health_check_failed", error=str(exc))
            return DatabaseHealthResponse(
                status=HealthStatus.UNHEALTHY,
                error=str(exc),
            )

    async def check_redis(self) -> RedisHealthResponse:
        """
        Verify the Redis connection and collect server metrics.

        Returns:
            ``RedisHealthResponse`` with status, latency, version, and memory info.
        """
        result = await redis_client.health_check()

        if result.get("status") == "healthy":
            return RedisHealthResponse(
                status=HealthStatus.HEALTHY,
                latency_ms=result.get("latency_ms"),  # type: ignore[arg-type]
                version=result.get("version"),  # type: ignore[arg-type]
                used_memory_human=result.get("used_memory_human"),  # type: ignore[arg-type]
                connected_clients=result.get("connected_clients"),  # type: ignore[arg-type]
            )

        return RedisHealthResponse(
            status=HealthStatus.UNHEALTHY,
            error=result.get("error"),  # type: ignore[arg-type]
        )

    async def check_system(self) -> SystemHealthResponse:
        """
        Collect host system resource metrics.

        Gathers CPU utilisation, memory usage, and disk usage from the host
        system via ``psutil``.

        Returns:
            ``SystemHealthResponse`` with CPU, memory, disk, and uptime metrics.
        """
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        uptime_seconds = round(time.time() - _process_start_time, 1)

        return SystemHealthResponse(
            cpu_percent=cpu_percent,
            memory_total_mb=round(memory.total / (1024 ** 2), 1),
            memory_used_mb=round(memory.used / (1024 ** 2), 1),
            memory_percent=memory.percent,
            disk_total_gb=round(disk.total / (1024 ** 3), 2),
            disk_used_gb=round(disk.used / (1024 ** 3), 2),
            disk_percent=disk.percent,
            uptime_seconds=uptime_seconds,
        )

    async def check_overall(self) -> HealthCheckResponse:
        """
        Perform an aggregate health check of all critical backend components.

        Probes the database and Redis concurrently, then derives an overall
        status:
        - ``healthy`` — all components are healthy.
        - ``degraded`` — at least one component is degraded.
        - ``unhealthy`` — at least one critical component is unreachable.

        Returns:
            ``HealthCheckResponse`` with aggregate status and per-component map.
        """
        import asyncio

        db_health, redis_health = await asyncio.gather(
            self.check_database(),
            self.check_redis(),
        )

        components: dict[str, HealthStatus] = {
            "database": db_health.status,
            "redis": redis_health.status,
        }

        # Determine aggregate status using the worst-case component status
        if any(s == HealthStatus.UNHEALTHY for s in components.values()):
            overall_status = HealthStatus.UNHEALTHY
        elif any(s == HealthStatus.DEGRADED for s in components.values()):
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.HEALTHY

        return HealthCheckResponse(
            status=overall_status,
            version=settings.APP_VERSION,
            environment=settings.ENVIRONMENT.value,
            timestamp=datetime.now(UTC),
            components=components,
        )


# Module-level singleton
health_service: HealthService = HealthService()
