"""
SCADA system event request schema.

Validates incoming events from Supervisory Control and Data Acquisition
systems. SCADA events represent tag value changes, alarm state transitions,
setpoint modifications, and operator actions across industrial equipment.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class AlarmState(str, Enum):
    """Alarm state of the SCADA tag at the time of the event."""

    NORMAL = "normal"
    ALARM = "alarm"
    ACKNOWLEDGED = "acknowledged"
    CLEARED = "cleared"


class AlarmPriority(str, Enum):
    """Alarm priority level as defined in the SCADA system configuration."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SCADAEventType(str, Enum):
    """Valid event type identifiers for SCADA events."""

    TAG_CHANGE = "tag_change"
    ALARM_RAISED = "alarm_raised"
    ALARM_CLEARED = "alarm_cleared"
    ALARM_ACKNOWLEDGED = "alarm_acknowledged"
    SETPOINT_CHANGE = "setpoint_change"
    OPERATOR_ACTION = "operator_action"
    CONTROLLER_FAULT = "controller_fault"
    COMMUNICATION_LOSS = "communication_loss"


class SCADAPayload(BaseModel):
    """
    Validated payload for a SCADA event.

    Attributes:
        system_id: Identifier of the SCADA system or PLC unit.
        tag: OPC-UA tag path or legacy tag name (e.g. ``"PLC1.PUMP_01.STATUS"``).
        value: Current tag value as a string (covers numeric, boolean, string tags).
        previous_value: Previous tag value before this change, if known.
        engineering_unit: Engineering unit for numeric tags (e.g. ``"bar"``, ``"rpm"``).
        alarm_state: Current alarm state of the tag.
        alarm_priority: Alarm priority when the alarm state is ALARM.
        operator_id: ID of the operator who triggered the action (for manual changes).
        comment: Free-text operator comment attached to this event.
    """

    system_id: str = Field(
        ..., min_length=1, max_length=100, description="SCADA system or PLC identifier."
    )
    tag: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="SCADA tag path or tag name.",
        examples=["PLC1.PUMP_01.STATUS", "REACTOR.TEMP.T101"],
    )
    value: str = Field(
        ...,
        max_length=500,
        description="Current tag value (serialised as string for type-agnosticism).",
    )
    previous_value: str | None = Field(
        default=None,
        max_length=500,
        description="Previous tag value before this change.",
    )
    engineering_unit: str | None = Field(
        default=None, max_length=20, description="Engineering unit for numeric tags."
    )
    alarm_state: AlarmState = Field(
        default=AlarmState.NORMAL, description="Current alarm state."
    )
    alarm_priority: AlarmPriority | None = Field(
        default=None,
        description="Alarm priority (required when alarm_state is ALARM).",
    )
    operator_id: str | None = Field(
        default=None, max_length=100, description="Operator ID for manual actions."
    )
    comment: str | None = Field(
        default=None, max_length=1000, description="Operator comment."
    )


class SCADAEventRequest(BaseModel):
    """
    Inbound request schema for a POST /api/v1/events/scada call.

    Maps to a SCADA tag-change or alarm event from any connected control
    system.
    """

    plant_id: str = Field(..., min_length=1, max_length=100)
    zone_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(
        ..., description="UTC timestamp of the SCADA event."
    )
    event_type: SCADAEventType = Field(..., description="SCADA event subtype.")
    payload: SCADAPayload = Field(..., description="SCADA-specific event payload.")
    event_metadata: dict[str, Any] = Field(default_factory=dict)
    raw_source_id: str | None = Field(default=None, max_length=255)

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
