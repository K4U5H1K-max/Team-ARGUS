"""
Phase 2+ interface stubs.

These subscribers serve as placeholders for the capabilities to be built in
subsequent phases (Digital Twin, Risk Engine, Notifications, Knowledge Graph).
They are registered with Priority 10 and are non-critical.
"""

from typing import Any

import structlog

from app.schemas.events.base import EventSource, IndustrialEvent
from app.services.event_bus import BaseSubscriber, EventContext

logger = structlog.get_logger(__name__)





class RiskSubscriber(BaseSubscriber):
    """Placeholder for Compound Risk Detection engine."""

    @property
    def name(self) -> str:
        return "risk_engine"

    @property
    def priority(self) -> int:
        return 10

    @property
    def is_critical(self) -> bool:
        return False

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> Any:
        log = logger.bind(
            event_id=str(event.event_id),
            correlation_id=context.correlation_id,
        )
        log.debug("risk_engine_stub_executed")
        return None


class NotificationSubscriber(BaseSubscriber):
    """Placeholder for real-time alerts and notifications."""

    @property
    def name(self) -> str:
        return "notifications"

    @property
    def priority(self) -> int:
        return 10

    @property
    def is_critical(self) -> bool:
        return False

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> Any:
        log = logger.bind(
            event_id=str(event.event_id),
            correlation_id=context.correlation_id,
        )
        log.debug("notifications_stub_executed")
        return None


class KnowledgeGraphSubscriber(BaseSubscriber):
    """Placeholder for Safety Knowledge Graph updates."""

    @property
    def name(self) -> str:
        return "knowledge_graph"

    @property
    def priority(self) -> int:
        return 10

    @property
    def is_critical(self) -> bool:
        return False

    @property
    def supported_sources(self) -> set[EventSource] | None:
        return None

    async def process(self, event: IndustrialEvent, context: EventContext) -> Any:
        log = logger.bind(
            event_id=str(event.event_id),
            correlation_id=context.correlation_id,
        )
        log.debug("knowledge_graph_stub_executed")
        return None
