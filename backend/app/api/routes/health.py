"""
Health check route handlers for the ARGUS backend.

Exposes four endpoints under the ``/health`` prefix:

- ``GET /health`` — Aggregate health of all components.
- ``GET /health/db`` — PostgreSQL connection health.
- ``GET /health/redis`` — Redis connection health.
- ``GET /health/system`` — Host system resource metrics.

Design notes:
- Health endpoints are intentionally placed outside the ``/api/v1/`` prefix
  so that load balancers and container orchestrators can probe them without
  API version knowledge.
- Endpoints return the appropriate HTTP status code based on component health:
  200 for healthy, 503 for unhealthy or degraded.  This allows health checks
  to be wired directly into load balancer health probe rules.
- No authentication is required on health endpoints — they are public by
  design (though in hardened deployments they may be network-restricted).
"""

import structlog
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.schemas.common import APIResponse
from app.schemas.health import (
    DatabaseHealthResponse,
    HealthCheckResponse,
    HealthStatus,
    RedisHealthResponse,
    SystemHealthResponse,
)
from app.services.health import health_service

logger = structlog.get_logger(__name__)

router = APIRouter(tags=["Health"])


def _status_code_for(health_status: HealthStatus) -> int:
    """
    Map a ``HealthStatus`` value to an appropriate HTTP status code.

    Returns 200 for ``healthy``, 503 for ``degraded`` or ``unhealthy``.
    This convention allows load balancers to remove unhealthy instances
    from the rotation automatically.
    """
    return (
        status.HTTP_200_OK
        if health_status == HealthStatus.HEALTHY
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )


@router.get(
    "/health",
    response_model=APIResponse[HealthCheckResponse],
    summary="Aggregate health check",
    description=(
        "Returns the aggregate health status of all critical backend components "
        "(database, Redis). Returns HTTP 200 if all components are healthy, "
        "HTTP 503 if any component is unhealthy or degraded."
    ),
    operation_id="get_health",
)
async def get_health() -> JSONResponse:
    """
    Aggregate health check endpoint.

    Probes all critical components concurrently and returns an overall status.

    Returns:
        JSON response with aggregate health, version, environment, timestamp,
        and per-component status map.
    """
    result = await health_service.check_overall()
    http_status = _status_code_for(result.status)

    return JSONResponse(
        status_code=http_status,
        content=APIResponse[HealthCheckResponse](
            success=result.status == HealthStatus.HEALTHY,
            message=f"System is {result.status.value}.",
            data=result,
        ).model_dump(mode="json"),
    )


@router.get(
    "/health/db",
    response_model=APIResponse[DatabaseHealthResponse],
    summary="Database health check",
    description=(
        "Verifies PostgreSQL connectivity by executing a lightweight SELECT 1 "
        "query and reports connection pool utilisation."
    ),
    operation_id="get_health_db",
)
async def get_health_db() -> JSONResponse:
    """
    PostgreSQL database health check endpoint.

    Returns:
        JSON response with database status, query latency, and pool metrics.
    """
    result = await health_service.check_database()
    http_status = _status_code_for(result.status)

    return JSONResponse(
        status_code=http_status,
        content=APIResponse[DatabaseHealthResponse](
            success=result.status == HealthStatus.HEALTHY,
            message=f"Database is {result.status.value}.",
            data=result,
        ).model_dump(mode="json"),
    )


@router.get(
    "/health/redis",
    response_model=APIResponse[RedisHealthResponse],
    summary="Redis health check",
    description=(
        "Verifies Redis connectivity via PING and reports server version, "
        "memory usage, and connected client count."
    ),
    operation_id="get_health_redis",
)
async def get_health_redis() -> JSONResponse:
    """
    Redis health check endpoint.

    Returns:
        JSON response with Redis status, PING latency, version, and memory usage.
    """
    result = await health_service.check_redis()
    http_status = _status_code_for(result.status)

    return JSONResponse(
        status_code=http_status,
        content=APIResponse[RedisHealthResponse](
            success=result.status == HealthStatus.HEALTHY,
            message=f"Redis is {result.status.value}.",
            data=result,
        ).model_dump(mode="json"),
    )


@router.get(
    "/health/system",
    response_model=APIResponse[SystemHealthResponse],
    summary="System resource health check",
    description=(
        "Returns host system metrics: CPU utilisation, memory usage, "
        "disk usage, and process uptime."
    ),
    operation_id="get_health_system",
)
async def get_health_system() -> JSONResponse:
    """
    System resource health check endpoint.

    Returns:
        JSON response with CPU, memory, disk, and uptime metrics.
    """
    result = await health_service.check_system()

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=APIResponse[SystemHealthResponse](
            success=True,
            message="System metrics retrieved.",
            data=result,
        ).model_dump(mode="json"),
    )
