"""
Unit tests for the EventRegistry and EventRouter.

Verifies:
- All 7 sources are registered after setup_event_registries() is called.
- get_normaliser() returns the correct normaliser type per source.
- is_valid_event_type() correctly accepts and rejects event type strings.
- get_valid_event_types() returns the full frozenset per source.
- EventRouter.route() calls the registered handler and returns a ROUTED event.
- Unregistered sources raise ValueError from both registry and router.

No database, Redis, or HTTP calls are made in this file.
"""

import pytest

from app.schemas.events.base import EventSource, EventStatus, IndustrialEvent
from app.services.event_registry import EventRegistry
from app.services.event_router import EventRouter
from app.services.normalizers.cctv import CCTVNormalizer
from app.services.normalizers.maintenance import MaintenanceNormalizer
from app.services.normalizers.permit import PermitNormalizer
from app.services.normalizers.scada import SCADANormalizer
from app.services.normalizers.sensor import SensorNormalizer
from app.services.normalizers.shift import ShiftNormalizer
from app.services.normalizers.worker_location import WorkerLocationNormalizer
from app.services.registry_setup import setup_event_registries


@pytest.fixture(autouse=True)
def reset_registries() -> None:
    """
    Reset the class-level registry dicts before each test to prevent
    state leakage between tests.
    """
    EventRegistry._normalisers.clear()
    EventRegistry._event_types.clear()
    EventRouter._handlers.clear()


class TestEventRegistrySetup:
    """Verify that setup_event_registries registers all 7 sources correctly."""

    def test_all_seven_sources_registered_after_setup(self) -> None:
        setup_event_registries()
        registered = {s.value for s in EventRegistry.registered_sources()}
        expected = {s.value for s in EventSource}
        assert expected == registered

    def test_all_seven_handlers_registered_after_setup(self) -> None:
        setup_event_registries()
        registered = {s.value for s in EventRouter.registered_sources()}
        expected = {s.value for s in EventSource}
        assert expected == registered


class TestEventRegistryNormaliserMapping:
    """Verify get_normaliser() returns the correct type per source."""

    def setup_method(self) -> None:
        setup_event_registries()

    def test_sensor_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.IOT_SENSOR)
        assert isinstance(normaliser, SensorNormalizer)

    def test_scada_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.SCADA)
        assert isinstance(normaliser, SCADANormalizer)

    def test_permit_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.PERMIT_TO_WORK)
        assert isinstance(normaliser, PermitNormalizer)

    def test_maintenance_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.MAINTENANCE)
        assert isinstance(normaliser, MaintenanceNormalizer)

    def test_shift_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.SHIFT_LOG)
        assert isinstance(normaliser, ShiftNormalizer)

    def test_worker_location_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.WORKER_LOCATION)
        assert isinstance(normaliser, WorkerLocationNormalizer)

    def test_cctv_normaliser_type(self) -> None:
        normaliser = EventRegistry.get_normaliser(EventSource.CCTV)
        assert isinstance(normaliser, CCTVNormalizer)

    def test_get_normaliser_returns_new_instance_each_time(self) -> None:
        """Each call must return a fresh instance, not a shared singleton."""
        n1 = EventRegistry.get_normaliser(EventSource.IOT_SENSOR)
        n2 = EventRegistry.get_normaliser(EventSource.IOT_SENSOR)
        assert n1 is not n2

    def test_unregistered_source_raises_value_error(self) -> None:
        EventRegistry._normalisers.clear()
        with pytest.raises(ValueError, match="No normaliser registered"):
            EventRegistry.get_normaliser(EventSource.IOT_SENSOR)


class TestEventRegistryEventTypes:
    """Verify event type validation logic."""

    def setup_method(self) -> None:
        setup_event_registries()

    def test_valid_sensor_event_type_accepted(self) -> None:
        assert EventRegistry.is_valid_event_type(
            EventSource.IOT_SENSOR, "temperature_reading"
        )

    def test_invalid_sensor_event_type_rejected(self) -> None:
        assert not EventRegistry.is_valid_event_type(
            EventSource.IOT_SENSOR, "not_a_real_event_type"
        )

    def test_valid_scada_event_type_accepted(self) -> None:
        assert EventRegistry.is_valid_event_type(EventSource.SCADA, "alarm_raised")

    def test_valid_permit_event_type_accepted(self) -> None:
        assert EventRegistry.is_valid_event_type(
            EventSource.PERMIT_TO_WORK, "permit_approved"
        )

    def test_valid_cctv_event_type_accepted(self) -> None:
        assert EventRegistry.is_valid_event_type(EventSource.CCTV, "fire_detected")

    def test_valid_worker_location_event_type_accepted(self) -> None:
        assert EventRegistry.is_valid_event_type(
            EventSource.WORKER_LOCATION, "panic_alarm"
        )

    def test_cross_source_event_type_is_rejected(self) -> None:
        """An event type valid for SCADA should not be valid for SENSOR."""
        assert not EventRegistry.is_valid_event_type(
            EventSource.IOT_SENSOR, "alarm_raised"
        )

    def test_get_valid_event_types_returns_frozenset(self) -> None:
        types = EventRegistry.get_valid_event_types(EventSource.IOT_SENSOR)
        assert isinstance(types, frozenset)
        assert len(types) > 0

    def test_is_registered_returns_true_for_known_source(self) -> None:
        assert EventRegistry.is_registered(EventSource.CCTV)

    def test_is_registered_returns_false_after_clear(self) -> None:
        EventRegistry._normalisers.clear()
        assert not EventRegistry.is_registered(EventSource.CCTV)


class TestEventRouter:
    """Verify EventRouter dispatches correctly."""

    def setup_method(self) -> None:
        setup_event_registries()

    @pytest.mark.asyncio
    async def test_router_returns_routed_status(self) -> None:
        """Route a minimal IndustrialEvent and verify status becomes ROUTED."""
        from datetime import UTC, datetime
        import uuid

        event = IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.IOT_SENSOR,
            event_type="temperature_reading",
            plant_id="plant-001",
            zone_id="zone-A1",
            timestamp=datetime.now(UTC),
            received_at=datetime.now(UTC),
            payload={"device_id": "sensor-001", "value": 25.0},
            status=EventStatus.NORMALIZED,
        )

        routed = await EventRouter.route(event)
        assert routed.status == EventStatus.ROUTED

    @pytest.mark.asyncio
    async def test_router_routes_all_sources(self) -> None:
        """All 7 registered sources should be routable without error."""
        from datetime import UTC, datetime
        import uuid

        for source in EventSource:
            event = IndustrialEvent(
                event_id=uuid.uuid4(),
                source=source,
                event_type="test_event",
                plant_id="plant-001",
                zone_id="zone-A1",
                timestamp=datetime.now(UTC),
                received_at=datetime.now(UTC),
                payload={},
                status=EventStatus.NORMALIZED,
            )
            routed = await EventRouter.route(event)
            assert routed.status == EventStatus.ROUTED, (
                f"Source {source.value} did not return ROUTED status."
            )

    @pytest.mark.asyncio
    async def test_router_raises_for_unregistered_source(self) -> None:
        """Routing an event for an unregistered source raises ValueError."""
        from datetime import UTC, datetime
        import uuid

        EventRouter._handlers.clear()

        event = IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.CCTV,
            event_type="fire_detected",
            plant_id="plant-001",
            zone_id="zone-A1",
            timestamp=datetime.now(UTC),
            received_at=datetime.now(UTC),
            payload={},
            status=EventStatus.NORMALIZED,
        )

        with pytest.raises(ValueError, match="No handler registered"):
            await EventRouter.route(event)

    def test_router_is_registered_returns_true(self) -> None:
        assert EventRouter.is_registered(EventSource.SCADA)

    def test_router_registered_sources_returns_all_seven(self) -> None:
        sources = {s.value for s in EventRouter.registered_sources()}
        assert len(sources) == 7
