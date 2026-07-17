"""
Registry setup — bootstraps the EventRegistry and EventRouter at startup.

This module is imported once during application startup (inside the
``lifespan`` context manager in ``main.py``). It performs all registration
calls that wire together:
- EventSource → Normaliser class (via EventRegistry)
- EventSource → Handler class (via EventRouter)

Adding a new event source in future phases requires:
1. Implementing a Normaliser in ``app/services/normalizers/``.
2. Implementing a Handler in ``app/services/handlers/``.
3. Adding two lines here: one EventRegistry.register() and one
   EventRouter.register_handler() call.
   No other module needs to change.
"""

import structlog
from app.schemas.events.base import EventSource
from app.services.changeset_bus import ChangeSetBus
from app.services.event_bus import IndustrialEventBus
from app.services.event_registry import (
    CCTV_EVENT_TYPES,
    MAINTENANCE_EVENT_TYPES,
    PERMIT_EVENT_TYPES,
    SCADA_EVENT_TYPES,
    SENSOR_EVENT_TYPES,
    SHIFT_EVENT_TYPES,
    WORKER_LOCATION_EVENT_TYPES,
    EventRegistry,
)
from app.services.event_router import EventRouter
from app.services.handlers.cctv import CCTVHandler
from app.services.handlers.maintenance import MaintenanceHandler
from app.services.handlers.permit import PermitHandler
from app.services.handlers.scada import SCADAHandler
from app.services.handlers.sensor import SensorHandler
from app.services.handlers.shift import ShiftHandler
from app.services.handlers.worker_location import WorkerLocationHandler
from app.services.normalizers.cctv import CCTVNormalizer
from app.services.normalizers.maintenance import MaintenanceNormalizer
from app.services.normalizers.permit import PermitNormalizer
from app.services.normalizers.scada import SCADANormalizer
from app.services.normalizers.sensor import SensorNormalizer
from app.services.normalizers.shift import ShiftNormalizer
from app.services.normalizers.worker_location import WorkerLocationNormalizer
from app.subscribers.database import DatabaseSubscriber
from app.subscribers.digital_twin import DigitalTwinSubscriber
from app.subscribers.router import RouterSubscriber
from app.subscribers.stubs import (
    KnowledgeGraphSubscriber,
    NotificationSubscriber,
    RiskSubscriber,
)
from app.digital_twin.websocket.broadcaster import WebSocketChangeSetBroadcaster
from app.spatial_intelligence.subscriber import GeospatialSubscriber
from app.spatial_intelligence.store import RedisSpatialStore
from app.utils.redis_client import redis_client
from app.risk_engine.subscriber import RiskEngineSubscriber
from app.services.risk_bus import RiskBus
from app.risk_engine.websocket.broadcaster import WebSocketRiskBroadcaster
from app.knowledge_engine.subscriber import KnowledgeEngineSubscriber
from app.response_engine.subscriber import ResponseEngineSubscriber
from app.services.response_bus import ResponseBus
from app.response_engine.websocket.broadcaster import WebSocketResponseBroadcaster
from app.graph.subscriber import GraphUniversalSubscriber

logger = structlog.get_logger(__name__)


def setup_event_registries() -> None:
    """
    Register all event sources with the EventRegistry and EventRouter.

    Must be called exactly once during application startup, after the database
    and Redis connections are initialised (the handlers may need them in future
    phases).

    This function is idempotent — calling it multiple times overwrites existing
    registrations with the same values (no side effects).
    """
    # -------------------------------------------------------------------------
    # Register normalisers with the EventRegistry
    # -------------------------------------------------------------------------
    EventRegistry.register(EventSource.IOT_SENSOR, SensorNormalizer, SENSOR_EVENT_TYPES)
    EventRegistry.register(EventSource.SCADA, SCADANormalizer, SCADA_EVENT_TYPES)
    EventRegistry.register(EventSource.PERMIT_TO_WORK, PermitNormalizer, PERMIT_EVENT_TYPES)
    EventRegistry.register(EventSource.MAINTENANCE, MaintenanceNormalizer, MAINTENANCE_EVENT_TYPES)
    EventRegistry.register(EventSource.SHIFT_LOG, ShiftNormalizer, SHIFT_EVENT_TYPES)
    EventRegistry.register(
        EventSource.WORKER_LOCATION, WorkerLocationNormalizer, WORKER_LOCATION_EVENT_TYPES
    )
    EventRegistry.register(EventSource.CCTV, CCTVNormalizer, CCTV_EVENT_TYPES)

    # -------------------------------------------------------------------------
    # Register handlers with the EventRouter
    # -------------------------------------------------------------------------
    EventRouter.register_handler(EventSource.IOT_SENSOR, SensorHandler)
    EventRouter.register_handler(EventSource.SCADA, SCADAHandler)
    EventRouter.register_handler(EventSource.PERMIT_TO_WORK, PermitHandler)
    EventRouter.register_handler(EventSource.MAINTENANCE, MaintenanceHandler)
    EventRouter.register_handler(EventSource.SHIFT_LOG, ShiftHandler)
    EventRouter.register_handler(EventSource.WORKER_LOCATION, WorkerLocationHandler)
    EventRouter.register_handler(EventSource.CCTV, CCTVHandler)

    # -------------------------------------------------------------------------
    # Register subscribers with the Event Bus
    # -------------------------------------------------------------------------
    # Ensure idempotency by clearing existing subscribers first
    IndustrialEventBus.clear_subscribers()
    
    # Priority 0 (Critical)
    IndustrialEventBus.subscribe(DatabaseSubscriber())
    
    # Priority 1 (Non-Critical Routing)
    IndustrialEventBus.subscribe(RouterSubscriber())
    
    # Priority 10 (Future Downstream Systems)
    IndustrialEventBus.subscribe(DigitalTwinSubscriber())
    IndustrialEventBus.subscribe(RiskSubscriber())
    IndustrialEventBus.subscribe(NotificationSubscriber())
    IndustrialEventBus.subscribe(KnowledgeGraphSubscriber())

    # -----------------------------------------------------------------------
    # ChangeSet Subscribers (Phase 3+)
    # -----------------------------------------------------------------------
    ChangeSetBus.subscribe(WebSocketChangeSetBroadcaster())
    
    spatial_store = RedisSpatialStore(redis_client.get_client())
    ChangeSetBus.subscribe(GeospatialSubscriber(spatial_store))
    ChangeSetBus.subscribe(RiskEngineSubscriber())
    
    # -----------------------------------------------------------------------
    # RiskBus Subscribers (Phase 4+)
    # -----------------------------------------------------------------------
    RiskBus.subscribe(WebSocketRiskBroadcaster())
    RiskBus.subscribe(KnowledgeEngineSubscriber())
    RiskBus.subscribe(ResponseEngineSubscriber())
    
    # Instantiate the Graph Subscriber (listens to multiple buses)
    graph_subscriber = GraphUniversalSubscriber()
    RiskBus.subscribe(graph_subscriber)
    
    # -----------------------------------------------------------------------
    # ResponseBus Subscribers (Phase 6+)
    # -----------------------------------------------------------------------
    ResponseBus.subscribe(WebSocketResponseBroadcaster())
    ResponseBus.subscribe(graph_subscriber)

    logger.info(
        "event_registries_ready",
        registered_sources=[s.value for s in EventRegistry.registered_sources()],
        registered_handlers=[s.value for s in EventRouter.registered_sources()],
    )
