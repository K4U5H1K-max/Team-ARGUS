"""
Risk Event Bus.

ARGUS's third event bus. Distributes risk events to downstream consumers
like APIs, WebSockets, RAG, Compliance, and Emergency Response.
"""

import abc
import asyncio
from typing import Any
import structlog
from pydantic import BaseModel

logger = structlog.get_logger(__name__)


class RiskEvent(BaseModel):
    """Event emitted by the Risk Engine."""
    event_type: str  # e.g., "RiskDetected", "RiskUpdated", "RiskResolved"
    risk_id: str
    severity: str
    probability: float
    affected_zone: str | None = None
    affected_workers: list[str] = []
    affected_equipment: list[str] = []
    data: dict[str, Any]


class RiskSubscriber(abc.ABC):
    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @abc.abstractmethod
    async def process_risk(self, event: RiskEvent) -> None:
        pass


class _RiskBus:
    def __init__(self) -> None:
        self._subscribers: list[RiskSubscriber] = []

    def subscribe(self, subscriber: RiskSubscriber) -> None:
        if not any(sub.name == subscriber.name for sub in self._subscribers):
            self._subscribers.append(subscriber)
            logger.info("risk_subscriber_registered", subscriber=subscriber.name)

    async def publish(self, event: RiskEvent) -> None:
        if not self._subscribers:
            return

        logger.debug(
            "risk_publishing",
            risk_id=event.risk_id,
            event_type=event.event_type,
            subscriber_count=len(self._subscribers)
        )

        async def _safe_process(sub: RiskSubscriber) -> None:
            try:
                await sub.process_risk(event)
            except Exception as e:
                logger.error(
                    "risk_subscriber_failed",
                    subscriber=sub.name,
                    risk_id=event.risk_id,
                    error=str(e),
                )

        tasks = [_safe_process(sub) for sub in self._subscribers]
        await asyncio.gather(*tasks)


RiskBus = _RiskBus()
