"""
Evidence and Reasoning Graph Data Structures.

Provides the core structures passed through the LangGraph workflow.
Instead of disjointed outputs, all nodes enrich the `ReasoningGraph` object.
"""

from typing import Any
from pydantic import BaseModel, Field

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet


class Evidence(BaseModel):
    """A single piece of structured evidence."""
    source: str
    timestamp: str
    confidence: float
    data: dict[str, Any]


class SpatialRelationship(BaseModel):
    subject_id: str
    relation: str  # e.g., "NEAR", "INSIDE"
    target_id: str
    distance: float | None = None


class TemporalTrend(BaseModel):
    entity_id: str
    metric: str
    trend: str  # e.g., "RISING", "FALLING", "STABLE"
    rate_of_change: float


class KnowledgeRelationship(BaseModel):
    subject_id: str
    relation: str
    target_id: str


class TriggeredCondition(BaseModel):
    rule_id: str
    description: str
    severity: str


class ReasoningGraph(BaseModel):
    """
    The central reasoning artifact for the Risk Engine.
    Passed through and enriched by the LangGraph workflow.
    """
    changeset: DigitalTwinChangeSet
    
    # Enriched Evidence
    evidence: list[Evidence] = Field(default_factory=list)
    
    # Context
    context: dict[str, Any] = Field(default_factory=dict)
    
    # Relationships
    spatial_relationships: list[SpatialRelationship] = Field(default_factory=list)
    temporal_relationships: list[TemporalTrend] = Field(default_factory=list)
    knowledge_relationships: list[KnowledgeRelationship] = Field(default_factory=list)
    
    # Intermediate Conclusions
    intermediate_conclusions: list[str] = Field(default_factory=list)
    triggered_conditions: list[TriggeredCondition] = Field(default_factory=list)

    def add_evidence(self, ev: Evidence) -> None:
        self.evidence.append(ev)

    def add_spatial(self, rel: SpatialRelationship) -> None:
        self.spatial_relationships.append(rel)

    def add_temporal(self, trend: TemporalTrend) -> None:
        self.temporal_relationships.append(trend)

    def add_knowledge(self, rel: KnowledgeRelationship) -> None:
        self.knowledge_relationships.append(rel)
        
    def add_conclusion(self, conclusion: str) -> None:
        self.intermediate_conclusions.append(conclusion)
        
    def add_condition(self, condition: TriggeredCondition) -> None:
        self.triggered_conditions.append(condition)
