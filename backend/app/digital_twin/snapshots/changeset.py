"""
ChangeSet Engine.

Defines the DigitalTwinChangeSet, which serves as the standard, optimized payload
for downstream consumers (WebSockets, Geospatial Intelligence, Risk Engine) after
a successful state mutation.
"""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class EntityChange(BaseModel):
    """Represents a specific entity that was mutated."""
    entity_id: str
    entity_type: str
    version: int
    payload: dict[str, Any]


class DigitalTwinChangeSet(BaseModel):
    """
    Standard event for downstream consumers detailing what changed in the Digital Twin.
    """
    changeset_id: str = Field(..., description="Unique ID for this changeset.")
    correlation_id: str = Field(..., description="ID linking back to the original IndustrialEvent.")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    
    # Context
    plant_id: str | None = None
    affected_zones: list[str] = Field(default_factory=list)
    
    # Mutations
    changes: list[EntityChange] = Field(default_factory=list)

    def add_change(self, entity_id: str, entity_type: str, version: int, payload: dict[str, Any]) -> None:
        """Add a mutated entity to the changeset."""
        self.changes.append(
            EntityChange(
                entity_id=entity_id,
                entity_type=entity_type,
                version=version,
                payload=payload
            )
        )
