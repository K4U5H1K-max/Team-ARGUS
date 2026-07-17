"""
Sensor Manager.
"""

from app.digital_twin.entities.sensor import Sensor
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class SensorManager(BaseManager[Sensor]):
    """Manager for Sensor entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Sensor)

    async def handle_reading(
        self, sensor_id: str, plant_id: str, zone_id: str, 
        sensor_type: str, value: float, unit: str, quality: str
    ) -> Sensor:
        """Process a normal sensor reading."""
        sensor = await self.get_or_create(
            sensor_id, plant_id=plant_id, zone_id=zone_id, sensor_type=sensor_type
        )
        sensor.update_reading(value, unit, quality)
        await self.save(sensor)
        return sensor

    async def handle_fault(
        self, sensor_id: str, plant_id: str, zone_id: str, fault_code: str
    ) -> Sensor:
        """Process a sensor fault event."""
        # Using a dummy sensor type if creating for the first time during a fault
        sensor = await self.get_or_create(
            sensor_id, plant_id=plant_id, zone_id=zone_id, sensor_type="unknown"
        )
        sensor.set_fault(fault_code)
        await self.save(sensor)
        return sensor

    async def handle_offline(
        self, sensor_id: str, plant_id: str, zone_id: str
    ) -> Sensor:
        """Process a sensor offline event."""
        sensor = await self.get_or_create(
            sensor_id, plant_id=plant_id, zone_id=zone_id, sensor_type="unknown"
        )
        sensor.set_offline()
        await self.save(sensor)
        return sensor
