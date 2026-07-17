"""
Digital Twin Service.
"""

import structlog

from app.digital_twin.managers.machine_manager import MachineManager
from app.digital_twin.managers.maintenance_manager import MaintenanceManager
from app.digital_twin.managers.permit_manager import PermitManager
from app.digital_twin.managers.plant_manager import PlantManager
from app.digital_twin.managers.sensor_manager import SensorManager
from app.digital_twin.managers.worker_manager import WorkerManager
from app.digital_twin.managers.zone_manager import ZoneManager
from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.digital_twin.store.base import DigitalTwinStore
from app.schemas.events.base import EventSource, IndustrialEvent
from app.services.changeset_bus import ChangeSetBus

logger = structlog.get_logger(__name__)


class DigitalTwinService:
    """
    Coordinates updates to the Digital Twin based on incoming IndustrialEvents.
    """

    def __init__(self, store: DigitalTwinStore) -> None:
        self.store = store
        self.sensor_mgr = SensorManager(store)
        self.worker_mgr = WorkerManager(store)
        self.machine_mgr = MachineManager(store)
        self.permit_mgr = PermitManager(store)
        self.maintenance_mgr = MaintenanceManager(store)
        self.zone_mgr = ZoneManager(store)
        self.plant_mgr = PlantManager(store)

    async def handle_event(self, event: IndustrialEvent) -> None:
        """
        Interpret the IndustrialEvent and route to the appropriate manager.
        Generates and broadcasts a ChangeSet on success.
        """
        log = logger.bind(event_id=str(event.event_id), source=event.source.value)
        
        # Initialize a new ChangeSet
        import uuid
        changeset = DigitalTwinChangeSet(
            changeset_id=str(uuid.uuid4()),
            correlation_id=context.correlation_id if hasattr(event, "correlation_id") else str(event.event_id),
            plant_id=event.plant_id
        )
        # We will add affected zones dynamically
        zones = set()
        if event.zone_id:
            zones.add(event.zone_id)
            
        try:
            if event.source == EventSource.IOT_SENSOR:
                await self._handle_sensor_event(event, changeset, zones)
            elif event.source == EventSource.WORKER_LOCATION:
                await self._handle_worker_event(event, changeset, zones)
            elif event.source == EventSource.SCADA:
                await self._handle_scada_event(event, changeset, zones)
            elif event.source == EventSource.PERMIT_TO_WORK:
                await self._handle_permit_event(event, changeset, zones)
            elif event.source == EventSource.MAINTENANCE:
                await self._handle_maintenance_event(event, changeset, zones)
            elif event.source == EventSource.SHIFT_LOG:
                await self._handle_shift_event(event, changeset, zones)
            elif event.source == EventSource.CCTV_ANALYTICS:
                log.debug("cctv_event_ignored_for_now")
            else:
                log.warning("unhandled_event_source_in_dt")
                
            if changeset.changes:
                changeset.affected_zones = list(zones)
                await ChangeSetBus.publish(changeset)
                
        except Exception as exc:
            log.error("digital_twin_update_failed", error=str(exc))
            raise

    async def _handle_sensor_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        sensor_id = payload.get("device_id")
        sensor_type = payload.get("sensor_type")
        entity = None
        
        if event.event_type.endswith("_reading"):
            value = payload.get("value")
            unit = payload.get("unit")
            quality = payload.get("reading_quality", "good")
            entity = await self.sensor_mgr.handle_reading(
                sensor_id, event.plant_id, event.zone_id, sensor_type, value, unit, quality
            )
        elif event.event_type == "sensor_fault":
            fault_code = payload.get("fault_code", "unknown")
            entity = await self.sensor_mgr.handle_fault(
                sensor_id, event.plant_id, event.zone_id, fault_code
            )
        elif event.event_type == "sensor_offline":
            entity = await self.sensor_mgr.handle_offline(
                sensor_id, event.plant_id, event.zone_id
            )
            
        if entity:
            changeset.add_change(entity.id, "Sensor", entity.version, entity.model_dump())

    async def _handle_worker_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        worker_id = payload.get("worker_id")
        entity = None
        
        if event.event_type == "location_update":
            entity = await self.worker_mgr.handle_location_update(
                worker_id, event.plant_id, event.zone_id
            )
            
        if entity:
            changeset.add_change(entity.id, "Worker", entity.version, entity.model_dump())

    async def _handle_scada_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        machine_id = payload.get("machine_id")
        entity = None
        
        if event.event_type == "machine_status":
            status = payload.get("status")
            entity = await self.machine_mgr.handle_status_update(
                machine_id, event.plant_id, event.zone_id, status
            )
        elif event.event_type == "telemetry":
            params = payload.get("parameters", {})
            entity = await self.machine_mgr.handle_parameter_update(
                machine_id, event.plant_id, event.zone_id, params
            )
            
        if entity:
            changeset.add_change(entity.id, "Machine", entity.version, entity.model_dump())

    async def _handle_permit_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        permit_id = payload.get("permit_id")
        entity = None
        
        if event.event_type == "permit_status_change":
            status = payload.get("status")
            permit_type = payload.get("permit_type", "general")
            entity = await self.permit_mgr.handle_status_update(
                permit_id, event.plant_id, event.zone_id, permit_type, status
            )
            
        if entity:
            changeset.add_change(entity.id, "Permit", entity.version, entity.model_dump())

    async def _handle_maintenance_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        activity_id = payload.get("activity_id")
        entity = None
        
        if event.event_type == "maintenance_status_change":
            status = payload.get("status")
            task_type = payload.get("task_type", "general")
            entity = await self.maintenance_mgr.handle_status_update(
                activity_id, event.plant_id, event.zone_id, task_type, status
            )
            
        if entity:
            changeset.add_change(entity.id, "MaintenanceActivity", entity.version, entity.model_dump())

    async def _handle_shift_event(self, event: IndustrialEvent, changeset: DigitalTwinChangeSet, zones: set[str]) -> None:
        payload = event.payload
        worker_id = payload.get("worker_id")
        entity = None
        
        if event.event_type == "worker_status":
            status = payload.get("status")
            entity = await self.worker_mgr.handle_status_update(
                worker_id, status
            )
            
        if entity:
            if entity.zone_id:
                zones.add(entity.zone_id)
            changeset.add_change(entity.id, "Worker", entity.version, entity.model_dump())
