"""
Permit-to-Work (PTW) event request schema.

Validates events from the Permit-to-Work management system. PTW events
represent the full lifecycle of work permits: creation, approval, rejection,
active work, suspension, closure, and expiry.

In industrial safety, permit-to-work systems are critical controls that
authorise potentially hazardous work activities. Every permit state change
must be captured as an event for audit trail integrity.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class PermitType(str, Enum):
    """Categories of work permits issued in the PTW system."""

    HOT_WORK = "hot_work"
    COLD_WORK = "cold_work"
    CONFINED_SPACE = "confined_space"
    ELECTRICAL_ISOLATION = "electrical_isolation"
    HEIGHT_WORK = "height_work"
    EXCAVATION = "excavation"
    RADIATION = "radiation"
    DIVING = "diving"
    GENERAL = "general"


class PermitStatus(str, Enum):
    """Current status of the permit in the PTW workflow."""

    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CLOSED = "closed"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class PermitEventType(str, Enum):
    """Valid event type identifiers for Permit-to-Work events."""

    PERMIT_CREATED = "permit_created"
    PERMIT_SUBMITTED = "permit_submitted"
    PERMIT_APPROVED = "permit_approved"
    PERMIT_REJECTED = "permit_rejected"
    PERMIT_ACTIVATED = "permit_activated"
    PERMIT_SUSPENDED = "permit_suspended"
    PERMIT_RESUMED = "permit_resumed"
    PERMIT_CLOSED = "permit_closed"
    PERMIT_EXPIRED = "permit_expired"
    PERMIT_CANCELLED = "permit_cancelled"


class PermitPayload(BaseModel):
    """
    Validated payload for a Permit-to-Work event.

    Attributes:
        permit_id: Unique identifier of the permit in the PTW system.
        permit_type: Category of work being authorised.
        permit_status: Current status of the permit.
        issued_by: User ID of the permit issuer (safety officer/area authority).
        issued_to: User ID or crew identifier that the permit is issued to.
        valid_from: Start of the permit's validity window (UTC).
        valid_until: End of the permit's validity window (UTC).
        work_description: Description of the authorised work activity.
        hazards: List of identified hazards associated with this work.
        required_ppe: Personal protective equipment required for this permit.
        isolation_points: List of energy isolation point identifiers.
        rejection_reason: Reason for rejection, if permit_status is REJECTED.
        approver_id: User ID of the approver (different from issuer).
    """

    permit_id: str = Field(
        ..., min_length=1, max_length=100, description="PTW system permit identifier."
    )
    permit_type: PermitType = Field(..., description="Category of authorised work.")
    permit_status: PermitStatus = Field(..., description="Current permit status.")
    issued_by: str = Field(
        ..., min_length=1, max_length=100, description="Issuer user identifier."
    )
    issued_to: str = Field(
        ..., min_length=1, max_length=100, description="Recipient user or crew ID."
    )
    valid_from: datetime = Field(..., description="Permit validity start (UTC).")
    valid_until: datetime = Field(..., description="Permit validity end (UTC).")
    work_description: str = Field(
        ..., min_length=1, max_length=2000, description="Description of authorised work."
    )
    hazards: list[str] = Field(
        default_factory=list,
        description="List of identified work hazards.",
        max_length=50,
    )
    required_ppe: list[str] = Field(
        default_factory=list,
        description="Required personal protective equipment.",
        max_length=30,
    )
    isolation_points: list[str] = Field(
        default_factory=list,
        description="Energy isolation point identifiers.",
        max_length=50,
    )
    rejection_reason: str | None = Field(
        default=None,
        max_length=1000,
        description="Rejection reason (required when permit_status is REJECTED).",
    )
    approver_id: str | None = Field(
        default=None, max_length=100, description="Approver user identifier."
    )

    @model_validator(mode="after")
    def validate_validity_window(self) -> "PermitPayload":
        """Ensure valid_until is after valid_from."""
        if self.valid_until <= self.valid_from:
            raise ValueError(
                "valid_until must be strictly after valid_from. "
                f"Got valid_from={self.valid_from.isoformat()}, "
                f"valid_until={self.valid_until.isoformat()}."
            )
        return self

    @model_validator(mode="after")
    def validate_rejection_reason_required(self) -> "PermitPayload":
        """Rejection reason must be provided when status is REJECTED."""
        if self.permit_status == PermitStatus.REJECTED and not self.rejection_reason:
            raise ValueError(
                "rejection_reason is required when permit_status is 'rejected'."
            )
        return self


class PermitEventRequest(BaseModel):
    """Inbound request schema for POST /api/v1/events/permit."""

    plant_id: str = Field(..., min_length=1, max_length=100)
    zone_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(..., description="UTC timestamp of the PTW event.")
    event_type: PermitEventType = Field(..., description="PTW event subtype.")
    payload: PermitPayload = Field(..., description="Permit-to-Work event payload.")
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
