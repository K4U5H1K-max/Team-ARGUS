"""
Maintenance event request schema.

Validates events from the Computerised Maintenance Management System (CMMS).
Maintenance events track work order lifecycles, equipment inspections,
predictive maintenance triggers, and breakdown responses.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class MaintenanceType(str, Enum):
    """Category of maintenance activity being performed."""

    PREVENTIVE = "preventive"
    CORRECTIVE = "corrective"
    PREDICTIVE = "predictive"
    CONDITION_BASED = "condition_based"
    BREAKDOWN = "breakdown"
    INSPECTION = "inspection"
    CALIBRATION = "calibration"
    LUBRICATION = "lubrication"
    OVERHAUL = "overhaul"


class WorkOrderStatus(str, Enum):
    """Lifecycle status of a maintenance work order."""

    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    ON_HOLD = "on_hold"
    PENDING_PARTS = "pending_parts"
    COMPLETED = "completed"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class WorkOrderPriority(str, Enum):
    """Priority level of the maintenance work order."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class MaintenanceEventType(str, Enum):
    """Valid event type identifiers for maintenance events."""

    WORK_ORDER_CREATED = "work_order_created"
    WORK_ORDER_ASSIGNED = "work_order_assigned"
    WORK_ORDER_STARTED = "work_order_started"
    WORK_ORDER_ON_HOLD = "work_order_on_hold"
    WORK_ORDER_COMPLETED = "work_order_completed"
    WORK_ORDER_CLOSED = "work_order_closed"
    WORK_ORDER_CANCELLED = "work_order_cancelled"
    INSPECTION_SCHEDULED = "inspection_scheduled"
    INSPECTION_COMPLETED = "inspection_completed"
    BREAKDOWN_REPORTED = "breakdown_reported"
    PARTS_REQUESTED = "parts_requested"


class MaintenancePayload(BaseModel):
    """
    Validated payload for a maintenance work order event.

    Attributes:
        work_order_id: Unique identifier in the CMMS.
        equipment_id: Identifier of the equipment under maintenance.
        equipment_tag: Plant tag reference for the equipment.
        maintenance_type: Category of maintenance activity.
        work_order_status: Current lifecycle status of the work order.
        priority: Work order priority level.
        technician_id: ID of the assigned technician or crew.
        estimated_duration_hours: Estimated time to complete the work.
        actual_duration_hours: Actual time taken (populated on completion).
        description: Description of the work to be performed.
        findings: Technician findings or observations during the work.
        parts_used: List of spare parts used (part number / description pairs).
        failure_code: Equipment failure code from the CMMS catalogue.
    """

    work_order_id: str = Field(
        ..., min_length=1, max_length=100, description="CMMS work order identifier."
    )
    equipment_id: str = Field(
        ..., min_length=1, max_length=100, description="Equipment asset identifier."
    )
    equipment_tag: str | None = Field(
        default=None,
        max_length=100,
        description="Plant engineering tag for the equipment.",
    )
    maintenance_type: MaintenanceType = Field(
        ..., description="Category of maintenance activity."
    )
    work_order_status: WorkOrderStatus = Field(
        ..., description="Current lifecycle status."
    )
    priority: WorkOrderPriority = Field(
        ..., description="Work order priority level."
    )
    technician_id: str | None = Field(
        default=None, max_length=100, description="Assigned technician identifier."
    )
    estimated_duration_hours: float | None = Field(
        default=None, ge=0.0, description="Estimated completion time in hours."
    )
    actual_duration_hours: float | None = Field(
        default=None, ge=0.0, description="Actual completion time in hours."
    )
    description: str = Field(
        ..., min_length=1, max_length=2000, description="Work description."
    )
    findings: str | None = Field(
        default=None, max_length=3000, description="Technician findings or observations."
    )
    parts_used: list[dict[str, str]] = Field(
        default_factory=list,
        description="Spare parts used: list of {part_number, description, quantity}.",
        max_length=100,
    )
    failure_code: str | None = Field(
        default=None, max_length=50, description="CMMS failure code."
    )


class MaintenanceEventRequest(BaseModel):
    """Inbound request schema for POST /api/v1/events/maintenance."""

    plant_id: str = Field(..., min_length=1, max_length=100)
    zone_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(..., description="UTC timestamp of the maintenance event.")
    event_type: MaintenanceEventType = Field(..., description="Maintenance event subtype.")
    payload: MaintenancePayload = Field(
        ..., description="Maintenance work order event payload."
    )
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
