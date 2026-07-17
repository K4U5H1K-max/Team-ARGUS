"""
Integration tests for the ARGUS health check endpoints.

Tests cover:
- GET /health (aggregate)
- GET /health/db (database)
- GET /health/redis (Redis)
- GET /health/system (system metrics)
- GET /api/v1/health (versioned mirror)

All tests mock the infrastructure layer so they run without live services.
Integration tests requiring live services are marked with
``@pytest.mark.integration`` (not executed in CI by default).
"""

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.schemas.health import HealthStatus


class TestRootEndpoint:
    """Tests for the root / endpoint."""

    async def test_root_returns_200(self, client: AsyncClient) -> None:
        """Root endpoint should return HTTP 200 with application metadata."""
        response = await client.get("/")
        assert response.status_code == 200

    async def test_root_response_contains_app_name(self, client: AsyncClient) -> None:
        """Root endpoint should include the application name in the response."""
        response = await client.get("/")
        data = response.json()
        assert "app" in data
        assert "ARGUS" in data["app"]

    async def test_root_response_contains_version(self, client: AsyncClient) -> None:
        """Root endpoint should expose the application version string."""
        response = await client.get("/")
        data = response.json()
        assert "version" in data
        assert data["version"] != ""

    async def test_root_response_contains_status(self, client: AsyncClient) -> None:
        """Root endpoint should report 'operational' status."""
        response = await client.get("/")
        data = response.json()
        assert data.get("status") == "operational"


class TestAggregateHealthEndpoint:
    """Tests for GET /health (aggregate health check)."""

    async def test_health_returns_healthy_when_all_components_up(
        self, client: AsyncClient
    ) -> None:
        """Aggregate health should return HTTP 200 when all components are healthy."""
        mock_db_result = {
            "status": HealthStatus.HEALTHY,
            "latency_ms": 1.5,
            "pool_size": 10,
            "checked_out_connections": 0,
            "error": None,
        }
        mock_redis_result = {
            "status": "healthy",
            "latency_ms": 0.8,
            "version": "7.0.0",
            "used_memory_human": "2M",
            "connected_clients": 1,
        }

        with (
            patch(
                "app.services.health.HealthService.check_database",
                new_callable=AsyncMock,
            ) as mock_db,
            patch(
                "app.utils.redis_client.RedisClient.health_check",
                new_callable=AsyncMock,
                return_value=mock_redis_result,
            ),
        ):
            from app.schemas.health import DatabaseHealthResponse

            mock_db.return_value = DatabaseHealthResponse(**mock_db_result)

            response = await client.get("/health")

        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert "data" in body

    async def test_health_returns_503_when_database_unhealthy(
        self, client: AsyncClient
    ) -> None:
        """Aggregate health should return HTTP 503 when the database is unreachable."""
        with (
            patch(
                "app.services.health.HealthService.check_database",
                new_callable=AsyncMock,
            ) as mock_db,
            patch(
                "app.utils.redis_client.RedisClient.health_check",
                new_callable=AsyncMock,
                return_value={"status": "healthy", "latency_ms": 1.0},
            ),
        ):
            from app.schemas.health import DatabaseHealthResponse

            mock_db.return_value = DatabaseHealthResponse(
                status=HealthStatus.UNHEALTHY,
                error="Connection refused",
            )

            response = await client.get("/health")

        assert response.status_code == 503

    async def test_health_response_has_required_fields(
        self, client: AsyncClient
    ) -> None:
        """Aggregate health response should always include all required fields."""
        with (
            patch(
                "app.services.health.HealthService.check_overall",
                new_callable=AsyncMock,
            ) as mock_overall,
        ):
            from datetime import UTC, datetime

            from app.schemas.health import HealthCheckResponse

            mock_overall.return_value = HealthCheckResponse(
                status=HealthStatus.HEALTHY,
                version="0.1.0",
                environment="development",
                timestamp=datetime.now(UTC),
                components={"database": HealthStatus.HEALTHY, "redis": HealthStatus.HEALTHY},
            )

            response = await client.get("/health")

        assert response.status_code == 200
        body = response.json()
        assert "success" in body
        assert "message" in body
        assert "data" in body
        data = body["data"]
        assert "status" in data
        assert "version" in data
        assert "environment" in data
        assert "timestamp" in data
        assert "components" in data


class TestDatabaseHealthEndpoint:
    """Tests for GET /health/db."""

    async def test_db_health_returns_200_when_healthy(
        self, client: AsyncClient
    ) -> None:
        """Database health endpoint should return 200 when the database is reachable."""
        with patch(
            "app.services.health.HealthService.check_database",
            new_callable=AsyncMock,
        ) as mock_check:
            from app.schemas.health import DatabaseHealthResponse

            mock_check.return_value = DatabaseHealthResponse(
                status=HealthStatus.HEALTHY,
                latency_ms=2.3,
                pool_size=10,
                checked_out_connections=1,
            )

            response = await client.get("/health/db")

        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["data"]["status"] == "healthy"

    async def test_db_health_returns_503_when_unhealthy(
        self, client: AsyncClient
    ) -> None:
        """Database health endpoint should return 503 when the database is unreachable."""
        with patch(
            "app.services.health.HealthService.check_database",
            new_callable=AsyncMock,
        ) as mock_check:
            from app.schemas.health import DatabaseHealthResponse

            mock_check.return_value = DatabaseHealthResponse(
                status=HealthStatus.UNHEALTHY,
                error="could not connect to server",
            )

            response = await client.get("/health/db")

        assert response.status_code == 503
        body = response.json()
        assert body["success"] is False


class TestRedisHealthEndpoint:
    """Tests for GET /health/redis."""

    async def test_redis_health_returns_200_when_healthy(
        self, client: AsyncClient
    ) -> None:
        """Redis health endpoint should return 200 when Redis is reachable."""
        with patch(
            "app.utils.redis_client.RedisClient.health_check",
            new_callable=AsyncMock,
            return_value={
                "status": "healthy",
                "latency_ms": 0.5,
                "version": "7.0.15",
                "used_memory_human": "3.5M",
                "connected_clients": 2,
            },
        ):
            response = await client.get("/health/redis")

        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["data"]["status"] == "healthy"

    async def test_redis_health_returns_503_when_unhealthy(
        self, client: AsyncClient
    ) -> None:
        """Redis health endpoint should return 503 when Redis is unreachable."""
        with patch(
            "app.utils.redis_client.RedisClient.health_check",
            new_callable=AsyncMock,
            return_value={"status": "unhealthy", "error": "Connection refused"},
        ):
            response = await client.get("/health/redis")

        assert response.status_code == 503


class TestSystemHealthEndpoint:
    """Tests for GET /health/system."""

    async def test_system_health_returns_200(self, client: AsyncClient) -> None:
        """System health endpoint should always return 200."""
        with patch(
            "app.services.health.HealthService.check_system",
            new_callable=AsyncMock,
        ) as mock_check:
            from app.schemas.health import SystemHealthResponse

            mock_check.return_value = SystemHealthResponse(
                cpu_percent=15.0,
                memory_total_mb=16384.0,
                memory_used_mb=4096.0,
                memory_percent=25.0,
                disk_total_gb=500.0,
                disk_used_gb=100.0,
                disk_percent=20.0,
                uptime_seconds=3600.0,
            )

            response = await client.get("/health/system")

        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        data = body["data"]
        assert "cpu_percent" in data
        assert "memory_percent" in data
        assert "disk_percent" in data
        assert "uptime_seconds" in data


class TestVersionedApiHealth:
    """Tests for GET /api/v1/health (versioned mirror)."""

    async def test_versioned_health_returns_200(self, client: AsyncClient) -> None:
        """Versioned /api/v1/health endpoint should function identically to /health."""
        with patch(
            "app.services.health.HealthService.check_overall",
            new_callable=AsyncMock,
        ) as mock_overall:
            from datetime import UTC, datetime

            from app.schemas.health import HealthCheckResponse

            mock_overall.return_value = HealthCheckResponse(
                status=HealthStatus.HEALTHY,
                version="0.1.0",
                environment="development",
                timestamp=datetime.now(UTC),
                components={"database": HealthStatus.HEALTHY, "redis": HealthStatus.HEALTHY},
            )

            response = await client.get("/api/v1/health")

        assert response.status_code == 200


class TestSecurityHeaders:
    """Tests that security headers are present on all responses."""

    async def test_security_headers_present_on_health(
        self, client: AsyncClient
    ) -> None:
        """Security headers should be injected on every response."""
        with patch(
            "app.services.health.HealthService.check_overall",
            new_callable=AsyncMock,
        ) as mock_overall:
            from datetime import UTC, datetime

            from app.schemas.health import HealthCheckResponse

            mock_overall.return_value = HealthCheckResponse(
                status=HealthStatus.HEALTHY,
                version="0.1.0",
                environment="development",
                timestamp=datetime.now(UTC),
                components={},
            )
            response = await client.get("/health")

        assert "x-content-type-options" in response.headers
        assert response.headers["x-content-type-options"] == "nosniff"
        assert "x-frame-options" in response.headers
        assert "x-xss-protection" in response.headers

    async def test_request_id_header_present(self, client: AsyncClient) -> None:
        """X-Request-ID header should be present in every response."""
        with patch(
            "app.services.health.HealthService.check_overall",
            new_callable=AsyncMock,
        ) as mock_overall:
            from datetime import UTC, datetime

            from app.schemas.health import HealthCheckResponse

            mock_overall.return_value = HealthCheckResponse(
                status=HealthStatus.HEALTHY,
                version="0.1.0",
                environment="development",
                timestamp=datetime.now(UTC),
                components={},
            )
            response = await client.get("/health")

        assert "x-request-id" in response.headers
        assert len(response.headers["x-request-id"]) == 36  # UUID4 length

    async def test_process_time_header_present(self, client: AsyncClient) -> None:
        """X-Process-Time header should be present in every response."""
        with patch(
            "app.services.health.HealthService.check_overall",
            new_callable=AsyncMock,
        ) as mock_overall:
            from datetime import UTC, datetime

            from app.schemas.health import HealthCheckResponse

            mock_overall.return_value = HealthCheckResponse(
                status=HealthStatus.HEALTHY,
                version="0.1.0",
                environment="development",
                timestamp=datetime.now(UTC),
                components={},
            )
            response = await client.get("/health")

        assert "x-process-time" in response.headers
        assert "ms" in response.headers["x-process-time"]
