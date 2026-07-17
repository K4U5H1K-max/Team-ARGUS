"""
IoT Sensor event request schema.

Validates incoming sensor reading events from IoT devices deployed across
the plant. Supports ten sensor types with optional threshold bounds and
reading quality indicators.
"""

from datetime import UTC, date, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class SensorType(str, Enum):
    """Supported physical measurement types for IoT sensors."""

    TEMPERATURE = "temperature"
    PRESSURE = "pressure"
    FLOW_RATE = "flow_rate"
    LEVEL = "level"
    VIBRATION = "vibration"
    GAS_CONCENTRATION = "gas_concentration"
    HUMIDITY = "humidity"
    VOLTAGE = "voltage"
    CURRENT = "current"
    POWER = "power"


class ReadingQuality(str, Enum):
    """OPC-UA inspired reading quality indicator for sensor data."""

    GOOD = "good"
    UNCERTAIN = "uncertain"
    BAD = "bad"


class SensorEventType(str, Enum):
    """Valid event type identifiers for IoT sensor events."""

    TEMPERATURE_READING = "temperature_reading"
    PRESSURE_READING = "pressure_reading"
    FLOW_RATE_READING = "flow_rate_reading"
    LEVEL_READING = "level_reading"
    VIBRATION_READING = "vibration_reading"
    GAS_CONCENTRATION_READING = "gas_concentration_reading"
    HUMIDITY_READING = "humidity_reading"
    VOLTAGE_READING = "voltage_reading"
    CURRENT_READING = "current_reading"
    POWER_READING = "power_reading"
    THRESHOLD_BREACH = "threshold_breach"
    SENSOR_FAULT = "sensor_fault"
    SENSOR_OFFLINE = "sensor_offline"


class SensorPayload(BaseModel):
    """
    Validated payload for an IoT sensor reading event.

    Attributes:
        device_id: Unique identifier of the physical sensor device.
        sensor_type: Physical quantity being measured.
        value: The measured numeric value.
        unit: Engineering unit string (e.g. ``"°C"``, ``"bar"``, ``"ppm"``).
        threshold_low: Lower bound for normal operation. Breach triggers HIGH severity.
        threshold_high: Upper bound for normal operation. Breach triggers HIGH severity.
        reading_quality: Signal quality of the measurement.
        calibration_date: Date of the most recent sensor calibration.
        firmware_version: Firmware version of the sensor device.
    """

    device_id: str = Field(
        ..., min_length=1, max_length=100, description="Physical sensor device ID."
    )
    sensor_type: SensorType = Field(..., description="Physical measurement type.")
    value: float = Field(..., description="Measured numeric value.")
    unit: str = Field(
        ..., min_length=1, max_length=20, description="Engineering unit (e.g. °C, bar)."
    )
    threshold_low: float | None = Field(
        default=None,
        description="Lower operational threshold. Values below this indicate HIGH severity.",
    )
    threshold_high: float | None = Field(
        default=None,
        description="Upper operational threshold. Values above this indicate HIGH severity.",
    )
    reading_quality: ReadingQuality = Field(
        default=ReadingQuality.GOOD, description="Signal quality of the reading."
    )
    calibration_date: date | None = Field(
        default=None, description="Date of most recent calibration."
    )
    firmware_version: str | None = Field(
        default=None,
        max_length=50,
        description="Sensor firmware version string.",
    )

    @model_validator(mode="after")
    def validate_thresholds_ordering(self) -> "SensorPayload":
        """Ensure threshold_low is strictly less than threshold_high when both are set."""
        if (
            self.threshold_low is not None
            and self.threshold_high is not None
            and self.threshold_low >= self.threshold_high
        ):
            raise ValueError(
                f"threshold_low ({self.threshold_low}) must be strictly less than "
                f"threshold_high ({self.threshold_high})."
            )
        return self


class SensorEventRequest(BaseModel):
    """
    Inbound request schema for a POST /api/v1/events/sensor call.

    All fields are validated by Pydantic before the normaliser is invoked.
    The ``payload`` field carries sensor-specific data validated by
    ``SensorPayload``.
    """

    plant_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Industrial plant identifier.",
        examples=["plant-001", "refinery-alpha"],
    )
    zone_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Zone or area identifier within the plant.",
        examples=["zone-A1", "pump-room-3"],
    )
    timestamp: datetime = Field(
        ...,
        description="UTC timestamp of the sensor reading at the device.",
    )
    event_type: SensorEventType = Field(
        ...,
        description="Specific sensor event type.",
    )
    payload: SensorPayload = Field(
        ..., description="Sensor-specific measurement payload."
    )
    event_metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional supplementary metadata (e.g. batch ID, gateway ID).",
    )
    raw_source_id: str | None = Field(
        default=None,
        max_length=255,
        description="Original event ID from the source system, if any.",
    )

    @field_validator("timestamp", mode="before")
    @classmethod
    def ensure_utc(cls, v: Any) -> datetime:
        """Ensure the timestamp is UTC-aware."""
        if isinstance(v, str):
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
            return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=UTC)
        return v
