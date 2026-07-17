"""
Normaliser for IoT Sensor events.

Converts a validated ``SensorEventRequest`` into a canonical ``IndustrialEvent``.

Severity derivation logic:
- BAD reading quality → CRITICAL (sensor malfunction, data unreliable)
- UNCERTAIN reading quality → MEDIUM
- Value outside [threshold_low, threshold_high] → HIGH (threshold breach)
- Value within 10% of a threshold → MEDIUM (approaching threshold)
- All other cases → INFO
"""

import uuid
from datetime import datetime

from app.schemas.events.base import EventSeverity, EventSource, EventStatus, IndustrialEvent
from app.schemas.events.sensor import ReadingQuality, SensorEventRequest
from app.services.normalizers.base import BaseNormalizer


class SensorNormalizer(BaseNormalizer):
    """Converts SensorEventRequest into a canonical IndustrialEvent."""

    def normalize(self, request: SensorEventRequest, received_at: datetime) -> IndustrialEvent:
        """
        Normalise a validated sensor reading request into an IndustrialEvent.

        Args:
            request: Validated ``SensorEventRequest`` from the API layer.
            received_at: UTC timestamp of when ARGUS received the request.

        Returns:
            A fully populated ``IndustrialEvent`` with NORMALIZED status.
        """
        payload = request.payload
        severity = self._derive_severity(payload)

        serialised_payload = {
            "device_id": payload.device_id,
            "sensor_type": payload.sensor_type.value,
            "value": payload.value,
            "unit": payload.unit,
            "threshold_low": payload.threshold_low,
            "threshold_high": payload.threshold_high,
            "reading_quality": payload.reading_quality.value,
            "calibration_date": (
                payload.calibration_date.isoformat()
                if payload.calibration_date is not None
                else None
            ),
            "firmware_version": payload.firmware_version,
        }

        return IndustrialEvent(
            event_id=uuid.uuid4(),
            source=EventSource.IOT_SENSOR,
            event_type=request.event_type.value,
            plant_id=request.plant_id,
            zone_id=request.zone_id,
            timestamp=request.timestamp,
            received_at=received_at,
            payload=serialised_payload,
            event_metadata=request.event_metadata,
            status=EventStatus.NORMALIZED,
            severity=severity,
            raw_source_id=request.raw_source_id,
        )

    @staticmethod
    def _derive_severity(payload: "SensorEventRequest.payload") -> EventSeverity:  # type: ignore[name-defined]
        """
        Derive operational severity from the sensor reading characteristics.

        Priority (highest to lowest):
        1. BAD reading quality → CRITICAL
        2. UNCERTAIN reading quality → MEDIUM
        3. Value outside defined thresholds → HIGH
        4. Value within 10% of a threshold → MEDIUM
        5. Default → INFO
        """
        from app.schemas.events.sensor import SensorPayload

        if not isinstance(payload, SensorPayload):
            return EventSeverity.INFO

        if payload.reading_quality == ReadingQuality.BAD:
            return EventSeverity.CRITICAL

        if payload.reading_quality == ReadingQuality.UNCERTAIN:
            return EventSeverity.MEDIUM

        # Threshold breach detection
        if payload.threshold_high is not None and payload.value > payload.threshold_high:
            return EventSeverity.HIGH

        if payload.threshold_low is not None and payload.value < payload.threshold_low:
            return EventSeverity.HIGH

        # Approaching threshold (within 10% of the operating range)
        if payload.threshold_low is not None and payload.threshold_high is not None:
            operating_range = payload.threshold_high - payload.threshold_low
            if operating_range > 0:
                margin = operating_range * 0.10
                if (
                    payload.value <= payload.threshold_low + margin
                    or payload.value >= payload.threshold_high - margin
                ):
                    return EventSeverity.MEDIUM

        return EventSeverity.INFO
