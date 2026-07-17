"""
API integration tests for the Event Ingestion endpoints.

Tests all 9 event endpoints:
- 7 POST ingest endpoints (one per source)
- GET /api/v1/events/{event_id}
- GET /api/v1/events (list with filters)

Approach:
- Uses the existing ``client`` and ``app_instance`` fixtures from conftest.py.
- Mocks the EventIngestionService to isolate API layer from database/service.
- Verifies: status codes, response envelope shape, error handling.

No live database or Redis connections are required.
"""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.schemas.events.base import (
    EventResponse,
    EventSeverity,
    EventSource,
    EventStatus,
)


# ---------------------------------------------------------------------------
# Shared test data factories
# ---------------------------------------------------------------------------


def _make_event_response(source: EventSource = EventSource.IOT_SENSOR) -> EventResponse:
    """Create a minimal EventResponse for mocking service return values."""
    return EventResponse(
        event_id=uuid.uuid4(),
        source=source,
        event_type="temperature_reading",
        plant_id="plant-001",
        zone_id="zone-A1",
        timestamp=datetime.now(UTC),
        received_at=datetime.now(UTC),
        processed_at=datetime.now(UTC),
        payload={"device_id": "sensor-001", "value": 25.0, "unit": "°C"},
        event_metadata={},
        status=EventStatus.PERSISTED,
        severity=EventSeverity.INFO,
        raw_source_id=None,
        created_at=datetime.now(UTC),
    )


def _sensor_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-A1",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "temperature_reading",
        "payload": {
            "device_id": "sensor-001",
            "sensor_type": "temperature",
            "value": 25.0,
            "unit": "°C",
            "reading_quality": "good",
        },
    }


def _scada_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-B2",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "tag_change",
        "payload": {
            "system_id": "PLC-01",
            "tag": "PLC1.PUMP_01.STATUS",
            "value": "1",
            "alarm_state": "normal",
        },
    }


def _permit_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-C3",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "permit_approved",
        "payload": {
            "permit_id": "PTW-2024-001",
            "permit_type": "cold_work",
            "permit_status": "approved",
            "issued_by": "officer-001",
            "issued_to": "crew-001",
            "valid_from": "2024-01-01T08:00:00Z",
            "valid_until": "2024-01-01T18:00:00Z",
            "work_description": "Routine maintenance.",
        },
    }


def _maintenance_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-D4",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "work_order_created",
        "payload": {
            "work_order_id": "WO-2024-001",
            "equipment_id": "PUMP-001",
            "maintenance_type": "corrective",
            "work_order_status": "open",
            "priority": "high",
            "description": "Replace worn pump seal.",
        },
    }


def _shift_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-A1",
        "timestamp": "2024-01-01T06:00:00Z",
        "event_type": "shift_started",
        "payload": {
            "shift_id": "SHIFT-2024-001",
            "shift_type": "day",
            "supervisor_id": "super-001",
            "crew_count": 12,
        },
    }


def _worker_location_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-A1",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "zone_entry",
        "payload": {
            "worker_id": "worker-001",
            "badge_id": "badge-001",
            "entry_type": "zone_entry",
            "is_authorised": True,
        },
    }


def _cctv_payload() -> dict:
    return {
        "plant_id": "plant-001",
        "zone_id": "zone-E5",
        "timestamp": "2024-01-01T10:00:00Z",
        "event_type": "person_detected",
        "payload": {
            "camera_id": "cam-001",
            "detection_type": "person_detected",
            "overall_confidence": 0.95,
            "frame_timestamp": "2024-01-01T10:00:00Z",
        },
    }


# ---------------------------------------------------------------------------
# POST ingest endpoint tests
# ---------------------------------------------------------------------------


class TestSensorIngestEndpoint:
    """Tests for POST /api/v1/events/sensor."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_sensor_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.IOT_SENSOR)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/sensor", json=_sensor_payload())

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_response_envelope_has_success_true(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.IOT_SENSOR)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/sensor", json=_sensor_payload())

        body = response.json()
        assert body["success"] is True

    @pytest.mark.asyncio
    async def test_response_contains_event_id(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.IOT_SENSOR)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/sensor", json=_sensor_payload())

        body = response.json()
        assert "event_id" in body["data"]

    @pytest.mark.asyncio
    async def test_invalid_sensor_event_returns_422(self, client: AsyncClient) -> None:
        """Missing required payload fields should yield HTTP 422."""
        response = await client.post("/api/v1/events/sensor", json={"plant_id": "p1"})
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_invalid_threshold_order_returns_422(self, client: AsyncClient) -> None:
        """threshold_low > threshold_high should yield HTTP 422."""
        payload = _sensor_payload()
        payload["payload"]["threshold_low"] = 80.0
        payload["payload"]["threshold_high"] = 10.0
        response = await client.post("/api/v1/events/sensor", json=payload)
        assert response.status_code == 422


class TestSCADAIngestEndpoint:
    """Tests for POST /api/v1/events/scada."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_scada_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.SCADA)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/scada", json=_scada_payload())

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_missing_tag_returns_422(self, client: AsyncClient) -> None:
        payload = _scada_payload()
        del payload["payload"]["tag"]
        response = await client.post("/api/v1/events/scada", json=payload)
        assert response.status_code == 422


class TestPermitIngestEndpoint:
    """Tests for POST /api/v1/events/permit."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_permit_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.PERMIT_TO_WORK)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/permit", json=_permit_payload())

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_invalid_validity_window_returns_422(self, client: AsyncClient) -> None:
        payload = _permit_payload()
        payload["payload"]["valid_from"] = "2024-01-01T20:00:00Z"
        payload["payload"]["valid_until"] = "2024-01-01T08:00:00Z"
        response = await client.post("/api/v1/events/permit", json=payload)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_rejected_permit_without_reason_returns_422(
        self, client: AsyncClient
    ) -> None:
        payload = _permit_payload()
        payload["event_type"] = "permit_rejected"
        payload["payload"]["permit_status"] = "rejected"
        payload["payload"].pop("rejection_reason", None)
        response = await client.post("/api/v1/events/permit", json=payload)
        assert response.status_code == 422


class TestMaintenanceIngestEndpoint:
    """Tests for POST /api/v1/events/maintenance."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_maintenance_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.MAINTENANCE)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post(
                "/api/v1/events/maintenance", json=_maintenance_payload()
            )

        assert response.status_code == 201


class TestShiftIngestEndpoint:
    """Tests for POST /api/v1/events/shift."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_shift_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.SHIFT_LOG)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/shift", json=_shift_payload())

        assert response.status_code == 201


class TestWorkerLocationIngestEndpoint:
    """Tests for POST /api/v1/events/worker-location."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_worker_location_event(
        self, client: AsyncClient
    ) -> None:
        mock_response = _make_event_response(EventSource.WORKER_LOCATION)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post(
                "/api/v1/events/worker-location", json=_worker_location_payload()
            )

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_partial_coordinates_returns_422(self, client: AsyncClient) -> None:
        payload = _worker_location_payload()
        payload["payload"]["latitude"] = 40.7
        # longitude intentionally absent — should fail paired coordinate validation
        response = await client.post(
            "/api/v1/events/worker-location", json=payload
        )
        assert response.status_code == 422


class TestCCTVIngestEndpoint:
    """Tests for POST /api/v1/events/cctv."""

    @pytest.mark.asyncio
    async def test_returns_201_on_valid_cctv_event(self, client: AsyncClient) -> None:
        mock_response = _make_event_response(EventSource.CCTV)
        with patch(
            "app.services.event_ingestion.EventIngestionService.ingest_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.post("/api/v1/events/cctv", json=_cctv_payload())

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_ppe_violation_without_missing_items_returns_422(
        self, client: AsyncClient
    ) -> None:
        payload = _cctv_payload()
        payload["event_type"] = "ppe_violation"
        payload["payload"]["detection_type"] = "ppe_violation"
        payload["payload"]["missing_ppe_items"] = []
        response = await client.post("/api/v1/events/cctv", json=payload)
        assert response.status_code == 422


# ---------------------------------------------------------------------------
# GET endpoint tests
# ---------------------------------------------------------------------------


class TestGetEventEndpoint:
    """Tests for GET /api/v1/events/{event_id}."""

    @pytest.mark.asyncio
    async def test_returns_200_when_event_found(self, client: AsyncClient) -> None:
        mock_response = _make_event_response()
        event_id = mock_response.event_id
        with patch(
            "app.services.event_ingestion.EventIngestionService.get_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.get(f"/api/v1/events/{event_id}")

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_response_contains_correct_event_id(self, client: AsyncClient) -> None:
        mock_response = _make_event_response()
        event_id = mock_response.event_id
        with patch(
            "app.services.event_ingestion.EventIngestionService.get_event",
            new=AsyncMock(return_value=mock_response),
        ):
            response = await client.get(f"/api/v1/events/{event_id}")

        body = response.json()
        assert body["data"]["event_id"] == str(event_id)

    @pytest.mark.asyncio
    async def test_returns_404_when_event_not_found(self, client: AsyncClient) -> None:
        with patch(
            "app.services.event_ingestion.EventIngestionService.get_event",
            new=AsyncMock(return_value=None),
        ):
            response = await client.get(f"/api/v1/events/{uuid.uuid4()}")

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_returns_422_for_invalid_uuid(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/events/not-a-valid-uuid")
        assert response.status_code == 422


class TestListEventsEndpoint:
    """Tests for GET /api/v1/events."""

    @pytest.mark.asyncio
    async def test_returns_200_with_empty_list(self, client: AsyncClient) -> None:
        mock_result = {
            "items": [],
            "total": 0,
            "page": 1,
            "page_size": 50,
            "total_pages": 0,
        }
        with patch(
            "app.services.event_ingestion.EventIngestionService.list_events",
            new=AsyncMock(return_value=mock_result),
        ):
            response = await client.get("/api/v1/events")

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_returns_paginated_response_shape(self, client: AsyncClient) -> None:
        mock_result = {
            "items": [_make_event_response()],
            "total": 1,
            "page": 1,
            "page_size": 50,
            "total_pages": 1,
        }
        with patch(
            "app.services.event_ingestion.EventIngestionService.list_events",
            new=AsyncMock(return_value=mock_result),
        ):
            response = await client.get("/api/v1/events")

        body = response.json()
        assert body["success"] is True
        assert "total" in body
        assert "page" in body
        assert "page_size" in body
        assert "total_pages" in body
        assert isinstance(body["data"], list)

    @pytest.mark.asyncio
    async def test_filter_by_source_passed_to_service(self, client: AsyncClient) -> None:
        """Verify source query param is accepted without 422."""
        mock_result = {"items": [], "total": 0, "page": 1, "page_size": 50, "total_pages": 0}
        with patch(
            "app.services.event_ingestion.EventIngestionService.list_events",
            new=AsyncMock(return_value=mock_result),
        ):
            response = await client.get("/api/v1/events?source=iot_sensor")

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_invalid_source_returns_422(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/events?source=invalid_source")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_limit_and_offset_accepted(self, client: AsyncClient) -> None:
        mock_result = {"items": [], "total": 0, "page": 1, "page_size": 10, "total_pages": 0}
        with patch(
            "app.services.event_ingestion.EventIngestionService.list_events",
            new=AsyncMock(return_value=mock_result),
        ):
            response = await client.get("/api/v1/events?limit=10&offset=0")

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_limit_above_200_returns_422(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/events?limit=201")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_negative_offset_returns_422(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/events?offset=-1")
        assert response.status_code == 422
