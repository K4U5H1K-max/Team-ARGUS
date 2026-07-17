"""
Sensor Entity for the Digital Twin.

Represents the live state of an IoT sensor device in the plant.
"""

from typing import Literal

from pydantic import Field

from app.digital_twin.entities.base import BaseDigitalTwinEntity

SensorStatus = Literal["online", "offline", "fault", "maintenance"]

class Sensor(BaseDigitalTwinEntity):
    """
    Domain entity representing an IoT sensor and its current reading.
    """

    plant_id: str = Field(..., description="ID of the plant this sensor belongs to.")
    zone_id: str = Field(..., description="ID of the zone this sensor is located in.")
    
    sensor_type: str = Field(..., description="Type of measurement (e.g., temperature).")
    status: SensorStatus = Field(default="online", description="Operational status.")
    
    current_value: float | None = Field(default=None, description="Latest reading value.")
    unit: str | None = Field(default=None, description="Unit of measurement.")
    reading_quality: str = Field(default="good", description="Quality of the last reading.")

    def update_reading(self, value: float, unit: str, quality: str) -> None:
        """Update the sensor's current live reading."""
        self.current_value = value
        self.unit = unit
        self.reading_quality = quality
        self.status = "online"
        self.increment_version()

    def set_fault(self, fault_code: str) -> None:
        """Mark the sensor as faulty."""
        self.status = "fault"
        self.metadata["fault_code"] = fault_code
        self.increment_version()

    def set_offline(self) -> None:
        """Mark the sensor as offline."""
        self.status = "offline"
        self.increment_version()
