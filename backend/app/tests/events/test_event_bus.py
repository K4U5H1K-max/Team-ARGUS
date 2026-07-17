"""
Unit tests for the Rigorous Internal Event Bus architecture.
"""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.services.event_bus import (
    BaseSubscriber,
    EventContext,
    IndustrialEventBus,
    PublishResult,
)
from app.subscribers.database import DatabaseSubscriber
from app.subscribers.router import RouterSubscriber


class DummySubscriber(BaseSubscriber):
    def __init__(self, name: str, priority: int, critical: bool = False, sources: set[EventSource] | None = None):
        self._name = name
        self._priority = priority
        self._critical = critical
        self._sources = sources

    @property
    def name(self) -> str:
        return self._name

    @property
    def priority(self) -> int:
        return self._priority

    @property
    def is_critical(self) -> bool:
        return self._critical

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return self._sources

    async def process(self, event: IndustrialEvent, context: EventContext) -> IndustrialEvent | None:
        return event.with_status(EventStatus.ROUTED)


class ExceptionSubscriber(BaseSubscriber):
    def __init__(self, name: str, priority: int, critical: bool = False):
        self._name = name
        self._priority = priority
        self._critical = critical

    @property
    def name(self) -> str:
        return self._name

    @property
    def priority(self) -> int:
        return self._priority

    @property
    def is_critical(self) -> bool:
        return self._critical

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> IndustrialEvent | None:
        raise ValueError(f"Subscriber {self._name} failed")


@pytest.fixture
def sample_event() -> IndustrialEvent:
    return IndustrialEvent(
        event_id=uuid.uuid4(),
        source=EventSource.IOT_SENSOR,
        event_type="temperature_reading",
        plant_id="plant-001",
        zone_id="zone-A1",
        timestamp=datetime.now(UTC),
        received_at=datetime.now(UTC),
        payload={"value": 25.0},
        status=EventStatus.NORMALIZED,
        severity=EventSeverity.INFO,
    )


@pytest.fixture
def dummy_context() -> EventContext:
    mock_session = AsyncMock(spec=AsyncSession)
    return EventContext(session=mock_session, correlation_id="test-corr-id")


class TestIndustrialEventBus:
    """Unit tests for the IndustrialEventBus."""

    def setup_method(self) -> None:
        IndustrialEventBus.clear_subscribers()

    def test_subscribe_maintains_priority_order(self) -> None:
        sub2 = DummySubscriber("sub2", priority=10)
        sub1 = DummySubscriber("sub1", priority=0)
        sub3 = DummySubscriber("sub3", priority=20)
        
        IndustrialEventBus.subscribe(sub2)
        IndustrialEventBus.subscribe(sub1)
        IndustrialEventBus.subscribe(sub3)
        
        assert len(IndustrialEventBus._subscribers) == 3
        assert IndustrialEventBus._subscribers[0] is sub1
        assert IndustrialEventBus._subscribers[1] is sub2
        assert IndustrialEventBus._subscribers[2] is sub3

    @pytest.mark.asyncio
    async def test_publish_without_subscribers_returns_original_event(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        result = await IndustrialEventBus.publish(sample_event, dummy_context)
        assert result.final_event is sample_event
        assert len(result.successful_subscribers) == 0

    @pytest.mark.asyncio
    async def test_publish_applies_subscriber_changes(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        IndustrialEventBus.subscribe(DummySubscriber("dummy", 0))
        result = await IndustrialEventBus.publish(sample_event, dummy_context)
        assert result.final_event.status == EventStatus.ROUTED
        assert "dummy" in result.successful_subscribers

    @pytest.mark.asyncio
    async def test_publish_isolates_non_critical_exceptions(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        IndustrialEventBus.subscribe(DummySubscriber("good", 0))
        IndustrialEventBus.subscribe(ExceptionSubscriber("bad", 1, critical=False))
        
        result = await IndustrialEventBus.publish(sample_event, dummy_context)
        assert "good" in result.successful_subscribers
        assert "bad" in result.failed_subscribers
        assert len(result.errors) == 1

    @pytest.mark.asyncio
    async def test_publish_aborts_on_critical_exceptions(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        IndustrialEventBus.subscribe(ExceptionSubscriber("bad-critical", 0, critical=True))
        
        with pytest.raises(ValueError, match="Subscriber bad-critical failed"):
            await IndustrialEventBus.publish(sample_event, dummy_context)

    @pytest.mark.asyncio
    async def test_publish_filters_by_source(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        # sample_event is IOT_SENSOR
        sub_all = DummySubscriber("all", 0)
        sub_sensor = DummySubscriber("sensor", 1, sources={EventSource.IOT_SENSOR})
        sub_scada = DummySubscriber("scada", 2, sources={EventSource.SCADA})

        IndustrialEventBus.subscribe(sub_all)
        IndustrialEventBus.subscribe(sub_sensor)
        IndustrialEventBus.subscribe(sub_scada)

        result = await IndustrialEventBus.publish(sample_event, dummy_context)
        assert "all" in result.successful_subscribers
        assert "sensor" in result.successful_subscribers
        assert "scada" not in result.successful_subscribers


class TestDatabaseSubscriber:
    """Unit tests for the DatabaseSubscriber."""

    @pytest.mark.asyncio
    async def test_process_persists_event(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        subscriber = DatabaseSubscriber()
        
        with patch("app.repositories.event_repository.EventRepository.create", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = sample_event
            with patch("app.repositories.event_repository.EventRepository.update_status", new_callable=AsyncMock) as mock_update:
                mock_update.return_value = sample_event.with_status(EventStatus.PERSISTED)
                
                result = await subscriber.process(sample_event, dummy_context)
                assert result is not None
                assert result.status == EventStatus.PERSISTED
                mock_create.assert_called_once()
                mock_update.assert_called_once()


class TestRouterSubscriber:
    """Unit tests for the RouterSubscriber."""

    @pytest.mark.asyncio
    async def test_process_routes_event(
        self, sample_event: IndustrialEvent, dummy_context: EventContext
    ) -> None:
        subscriber = RouterSubscriber()
        
        with patch("app.services.event_router.EventRouter.route", new_callable=AsyncMock) as mock_route:
            mock_route.return_value = sample_event.with_status(EventStatus.ROUTED)
            result = await subscriber.process(sample_event, dummy_context)
            assert result is not None
            assert result.status == EventStatus.ROUTED
            mock_route.assert_called_once_with(sample_event)
