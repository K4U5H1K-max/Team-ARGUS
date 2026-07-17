"""
CCTV analytics event request schema.

Validates events from AI-powered CCTV analytics systems. These events
represent detections made by computer vision models: PPE compliance checks,
intrusion detection, fire/smoke detection, and personnel counting.

CCTV events include bounding box data and confidence scores from the
underlying detection model, which will be consumed by the Digital Twin
and Risk Engine in future phases.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class DetectionType(str, Enum):
    """Category of object or behaviour detected by the CCTV analytics system."""

    PERSON_DETECTED = "person_detected"
    PPE_VIOLATION = "ppe_violation"
    PPE_COMPLIANT = "ppe_compliant"
    INTRUSION_DETECTED = "intrusion_detected"
    FIRE_DETECTED = "fire_detected"
    SMOKE_DETECTED = "smoke_detected"
    CROWD_DETECTED = "crowd_detected"
    VEHICLE_DETECTED = "vehicle_detected"
    FALL_DETECTED = "fall_detected"
    ABANDONED_OBJECT = "abandoned_object"
    LOITERING_DETECTED = "loitering_detected"


class CCTVEventType(str, Enum):
    """Valid event type identifiers for CCTV analytics events."""

    PERSON_DETECTED = "person_detected"
    PPE_VIOLATION = "ppe_violation"
    PPE_COMPLIANT = "ppe_compliant"
    INTRUSION_DETECTED = "intrusion_detected"
    FIRE_DETECTED = "fire_detected"
    SMOKE_DETECTED = "smoke_detected"
    CROWD_DETECTED = "crowd_detected"
    VEHICLE_DETECTED = "vehicle_detected"
    FALL_DETECTED = "fall_detected"
    ABANDONED_OBJECT = "abandoned_object"
    LOITERING_DETECTED = "loitering_detected"


class BoundingBox(BaseModel):
    """
    Pixel-coordinate bounding box for a detected object in a video frame.

    Attributes:
        x: Left edge x-coordinate (pixels from left of frame).
        y: Top edge y-coordinate (pixels from top of frame).
        width: Bounding box width in pixels.
        height: Bounding box height in pixels.
        label: Object class label from the detection model.
        confidence: Detection confidence (0.0 – 1.0).
        track_id: Object tracking ID across frames (assigned by tracker).
    """

    x: float = Field(..., ge=0.0, description="Left edge x-coordinate (pixels).")
    y: float = Field(..., ge=0.0, description="Top edge y-coordinate (pixels).")
    width: float = Field(..., gt=0.0, description="Bounding box width (pixels).")
    height: float = Field(..., gt=0.0, description="Bounding box height (pixels).")
    label: str = Field(..., min_length=1, max_length=100, description="Object class label.")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Detection confidence score (0–1)."
    )
    track_id: str | None = Field(
        default=None,
        max_length=50,
        description="Object tracker ID across frames.",
    )


class MissingPPEItem(str, Enum):
    """PPE items that may be detected as missing by the CCTV system."""

    HARD_HAT = "hard_hat"
    SAFETY_VEST = "safety_vest"
    SAFETY_GLASSES = "safety_glasses"
    GLOVES = "gloves"
    SAFETY_BOOTS = "safety_boots"
    FACE_SHIELD = "face_shield"
    RESPIRATOR = "respirator"
    HEARING_PROTECTION = "hearing_protection"


class CCTVPayload(BaseModel):
    """
    Validated payload for a CCTV analytics event.

    Attributes:
        camera_id: Unique identifier of the CCTV camera.
        camera_name: Human-readable camera name or location description.
        detection_type: The type of detection made by the analytics engine.
        overall_confidence: Aggregate confidence score for the detection.
        bounding_boxes: List of detected objects with coordinates and labels.
        frame_timestamp: Timestamp of the specific video frame that triggered the event.
        alert_triggered: Whether this detection triggered an automated alert.
        person_count: Number of persons detected in the frame (for crowd events).
        missing_ppe_items: List of PPE items detected as missing (for PPE events).
        analytics_engine: Name or version of the detection model that generated this event.
        frame_url: URL or storage path to the captured frame (for audit evidence).
    """

    camera_id: str = Field(
        ..., min_length=1, max_length=100, description="CCTV camera identifier."
    )
    camera_name: str | None = Field(
        default=None, max_length=200, description="Human-readable camera name."
    )
    detection_type: DetectionType = Field(
        ..., description="Category of detection."
    )
    overall_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Overall detection confidence (0–1)."
    )
    bounding_boxes: list[BoundingBox] = Field(
        default_factory=list,
        description="Detected objects with bounding coordinates.",
        max_length=200,
    )
    frame_timestamp: datetime = Field(
        ..., description="Timestamp of the video frame that triggered the event."
    )
    alert_triggered: bool = Field(
        default=False, description="Whether an automated alert was generated."
    )
    person_count: int | None = Field(
        default=None, ge=0, description="Number of persons detected."
    )
    missing_ppe_items: list[MissingPPEItem] = Field(
        default_factory=list,
        description="PPE items detected as missing (for PPE violation events).",
        max_length=20,
    )
    analytics_engine: str | None = Field(
        default=None, max_length=100, description="Detection model name or version."
    )
    frame_url: str | None = Field(
        default=None, max_length=1000, description="URL or storage path to captured frame."
    )

    @model_validator(mode="after")
    def validate_ppe_violation_has_missing_items(self) -> "CCTVPayload":
        """PPE violation events should include at least one missing PPE item."""
        if (
            self.detection_type == DetectionType.PPE_VIOLATION
            and not self.missing_ppe_items
        ):
            raise ValueError(
                "missing_ppe_items must contain at least one item "
                "when detection_type is 'ppe_violation'."
            )
        return self


class CCTVEventRequest(BaseModel):
    """Inbound request schema for POST /api/v1/events/cctv."""

    plant_id: str = Field(..., min_length=1, max_length=100)
    zone_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(
        ..., description="UTC timestamp when ARGUS received the CCTV event."
    )
    event_type: CCTVEventType = Field(..., description="CCTV analytics event subtype.")
    payload: CCTVPayload = Field(..., description="CCTV analytics event payload.")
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
