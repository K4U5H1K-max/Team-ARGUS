"""
Digital Twin Subscriber.

Listens to the IndustrialEventBus and translates raw events into domain state 
mutations via the DigitalTwinService.

Priority: 1
Critical: True (Failures here will fail the HTTP request to guarantee consistency)
"""

from app.digital_twin.services.digital_twin_service import DigitalTwinService
from app.digital_twin.store.redis_store import RedisDigitalTwinStore
from app.services.event_bus import BaseSubscriber, EventContext
from app.utils.redis_client import redis_client


class DigitalTwinSubscriber(BaseSubscriber):
    """
    Subscribes to all event sources and updates the live Digital Twin state.
    """

    # Priority 1: Runs immediately after Database persistence (Priority 0)
    priority: int = 1
    
    # Critical = True ensures that if Redis goes down, we fail the POST /event request,
    # ensuring the live model and historical database stay strictly in sync.
    is_critical: bool = True
    
    # Listens to all current valid sources
    supported_sources: set[str] = {
        "iot_sensor",
        "scada",
        "cctv_analytics",
        "permit_to_work",
        "maintenance",
        "shift_log",
        "worker_location",
    }
    
    @property
    def name(self) -> str:
        return "digital_twin"

    def __init__(self) -> None:
        """
        Initialise the subscriber by constructing the DigitalTwinStore and Service.
        """
        # Connect the store to the global Redis connection pool
        store = RedisDigitalTwinStore(redis_client.get_client())
        self.service = DigitalTwinService(store)

    async def process(self, context: EventContext) -> None:
        """
        Delegate the event to the Digital Twin Service for processing.
        """
        await self.service.handle_event(context.event)
