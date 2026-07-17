"""
Health check response schemas for the ARGUS backend.

These Pydantic models define the structure of responses from the health
check endpoints (``/health``, ``/health/db``, ``/health/redis``,
``/health/system``).

Using dedicated schemas (rather than raw dicts) ensures that:
- OpenAPI generates accurate, documented response schemas.
- Health payloads are validated and typed.
- Future fields can be added with backward-compatible defaults.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class HealthStatus(str, Enum):
    """
    Enumeration of possible component health states.

    Attributes:
        HEALTHY: The component is operating normally.
        DEGRADED: The component is reachable but exhibiting degraded performance.
        UNHEALTHY: The component is unreachable or returning errors.
    """

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class DatabaseHealthResponse(BaseModel):
    """Health status and diagnostics for the PostgreSQL database connection."""

    status: HealthStatus = Field(..., description="Overall database health status.")
    latency_ms: float | None = Field(
        default=None,
        description="Round-trip query latency in milliseconds.",
    )
    pool_size: int | None = Field(
        default=None,
        description="Configured connection pool size.",
    )
    checked_out_connections: int | None = Field(
        default=None,
        description="Number of connections currently in use.",
    )
    error: str | None = Field(
        default=None,
        description="Error message if the database is unhealthy.",
    )


class RedisHealthResponse(BaseModel):
    """Health status and diagnostics for the Redis cache connection."""

    status: HealthStatus = Field(..., description="Overall Redis health status.")
    latency_ms: float | None = Field(
        default=None,
        description="Round-trip PING latency in milliseconds.",
    )
    version: str | None = Field(default=None, description="Redis server version.")
    used_memory_human: str | None = Field(
        default=None,
        description="Current Redis memory usage (human-readable).",
    )
    connected_clients: int | None = Field(
        default=None,
        description="Number of clients connected to Redis.",
    )
    error: str | None = Field(
        default=None,
        description="Error message if Redis is unhealthy.",
    )


class SystemHealthResponse(BaseModel):
    """System resource metrics from the host running the ARGUS backend."""

    cpu_percent: float = Field(..., description="CPU utilisation percentage (0–100).")
    memory_total_mb: float = Field(..., description="Total system memory in megabytes.")
    memory_used_mb: float = Field(..., description="Used system memory in megabytes.")
    memory_percent: float = Field(..., description="Memory utilisation percentage (0–100).")
    disk_total_gb: float = Field(..., description="Total disk space in gigabytes.")
    disk_used_gb: float = Field(..., description="Used disk space in gigabytes.")
    disk_percent: float = Field(..., description="Disk utilisation percentage (0–100).")
    uptime_seconds: float = Field(
        ...,
        description="Process uptime in seconds since application startup.",
    )


class HealthCheckResponse(BaseModel):
    """
    Aggregate health check response for the top-level ``GET /health`` endpoint.

    Summarises the health of all critical backend components in a single
    response object.  Clients (monitoring systems, load balancers) should
    inspect ``status`` to determine overall system health.
    """

    status: HealthStatus = Field(
        ...,
        description=(
            "Aggregate health status. 'healthy' if all components are healthy, "
            "'degraded' if any component is degraded, 'unhealthy' if any "
            "critical component is unreachable."
        ),
    )
    version: str = Field(..., description="Application version string.")
    environment: str = Field(..., description="Deployment environment name.")
    timestamp: datetime = Field(..., description="UTC timestamp of this health check.")
    components: dict[str, HealthStatus] = Field(
        default_factory=dict,
        description="Per-component health status map.",
    )
