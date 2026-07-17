"""
Response Bus (Phase 6).

Pub/Sub event bus exclusively for orchestration telemetry and state transitions.
Downstream components (WebSockets, Audit Loggers, External APIs) subscribe here.
"""

from typing import Any, Protocol
import structlog
from pydantic import BaseModel

logger = structlog.get_logger(__name__)


class ResponseTelemetryEvent(BaseModel):
    """Base model for all response telemetry events."""
    event_type: str
    response_id: str
    timestamp: str
    data: dict[str, Any]


class ResponseSubscriber(Protocol):
    """Protocol for any service that wants to listen to ResponseTelemetry events."""
    @property
    def name(self) -> str:
        ...

    async def process_telemetry(self, event: ResponseTelemetryEvent) -> None:
        ...


class _ResponseBus:
    """
    In-memory Pub/Sub for response orchestration.
    In a real system, this would wrap Redis Pub/Sub, Kafka, or RabbitMQ.
    """
    def __init__(self) -> None:
        self._subscribers: list[ResponseSubscriber] = []

    def subscribe(self, subscriber: ResponseSubscriber) -> None:
        if subscriber not in self._subscribers:
            self._subscribers.append(subscriber)
            logger.debug(
                "response_subscriber_added", 
                subscriber=subscriber.name, 
                total=len(self._subscribers)
            )

    async def publish(self, event: ResponseTelemetryEvent) -> None:
        logger.debug(
            "response_bus_publish", 
            event_type=event.event_type, 
            response_id=event.response_id
        )
        for sub in self._subscribers:
            try:
                await sub.process_telemetry(event)
            except Exception as e:
                logger.error(
                    "response_subscriber_failed",
                    subscriber=sub.name,
                    error=str(e),
                    exc_info=True
                )


# Global Singleton instance
ResponseBus = _ResponseBus()
