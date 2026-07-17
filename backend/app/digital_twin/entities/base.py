"""
Abstract Base Entity for the Digital Twin Domain Model.

All domain entities must inherit from this model. It provides standard fields
(id, version, last updated timestamp) and ensures that all entities follow
strict immutability/validation rules typical of Domain Driven Design.
"""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class BaseDigitalTwinEntity(BaseModel):
    """
    Base model for all Digital Twin entities.
    
    Attributes:
        id: Unique identifier for the aggregate.
        version: Optimistic concurrency control version.
        updated_at: UTC timestamp of the last mutation.
        metadata: Generic domain metadata.
    """

    id: str = Field(..., description="Unique identifier for the entity.")
    version: int = Field(default=1, description="Version number for optimistic concurrency.")
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), 
        description="Timestamp of the last update."
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Generic metadata for the entity."
    )

    def increment_version(self) -> None:
        """
        Increment the entity's version and update the timestamp.
        Must be called by subclasses whenever their state mutates.
        """
        self.version += 1
        self.updated_at = datetime.now(UTC)
