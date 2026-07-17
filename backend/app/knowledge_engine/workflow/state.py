"""
LangGraph State Definition for the Knowledge Intelligence Engine.

The state tracks the progression from a RiskEvent through retrieval, 
extraction, knowledge fusion, ranking, pattern matching, compliance checking, 
and culminates in a SafetyIntelligenceCard.
"""

from typing import Any, TypedDict
from pydantic import BaseModel, Field
import datetime

from app.services.risk_bus import RiskEvent


class ExtractedKnowledge(BaseModel):
    """Raw Knowledge extracted from a single document."""
    document_id: str
    source_type: str
    title: str
    extracted_text: str
    applicable_regulations: list[str] = Field(default_factory=list)
    root_causes: list[str] = Field(default_factory=list)
    preventive_measures: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    relevance_score: float = 0.0


class FusedFinding(BaseModel):
    """
    A unified finding representing identical/similar facts across multiple sources.
    Improves explainability by grouping redundant extractions.
    """
    finding_id: str
    finding_type: str  # "Root Cause", "Preventive Measure", "Recommended Action", "Regulation"
    description: str
    supporting_document_ids: list[str] = Field(default_factory=list)


class ComplianceViolation(BaseModel):
    """A deterministic compliance violation."""
    violation_id: str
    regulation_id: str
    clause_id: str
    description: str
    supporting_document_ids: list[str] = Field(default_factory=list)


class HistoricalSimilarity(BaseModel):
    """Weighted composite similarity against a historical incident."""
    incident_id: str
    description: str
    spatial_similarity: float
    temporal_similarity: float
    equipment_similarity: float
    hazard_similarity: float
    sequence_similarity: float
    overall_similarity: float


class SafetyIntelligenceCard(BaseModel):
    """
    The authoritative output of Phase 5.
    A structured object consumed by downstream systems.
    Graph-ready with explicit IDs for future Neo4j integration.
    """
    risk_id: str
    risk_summary: str
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC).isoformat())
    version: str = "1.0"
    
    historical_timeline: list[dict[str, Any]] = Field(default_factory=list)
    root_causes: list[FusedFinding] = Field(default_factory=list)
    
    historical_similarity: list[HistoricalSimilarity] = Field(default_factory=list)
    
    applicable_sops: list[FusedFinding] = Field(default_factory=list)
    applicable_regulations: list[FusedFinding] = Field(default_factory=list)
    compliance_report: list[ComplianceViolation] = Field(default_factory=list)
    
    supporting_evidence: list[str] = Field(default_factory=list)  # relationship_ids or event_ids
    affected_assets: list[str] = Field(default_factory=list) # entity_ids
    affected_workers: list[str] = Field(default_factory=list) # entity_ids
    affected_zones: list[str] = Field(default_factory=list) # entity_ids
    
    recommended_actions: list[FusedFinding] = Field(default_factory=list) # Immediate/operational
    preventive_measures: list[FusedFinding] = Field(default_factory=list) # Structural/systemic
    
    lessons_learned: list[FusedFinding] = Field(default_factory=list)
    
    confidence_breakdown: dict[str, float] = Field(default_factory=dict)
    knowledge_sources: list[str] = Field(default_factory=list) # document_ids
    multi_collection_statistics: dict[str, int] = Field(default_factory=dict)
    
    # Optional LLM narrative
    narrative: str | None = None


class KnowledgeState(TypedDict):
    """
    The state passed through the Knowledge Engine LangGraph workflow.
    """
    risk_event: RiskEvent
    
    # Search Plan
    search_queries: list[str]
    search_filters: dict[str, Any]
    
    # Raw retrieved documents (IDs or chunks)
    retrieved_documents: list[dict[str, Any]]
    
    # Extracted Knowledge
    extracted_knowledge: list[ExtractedKnowledge]
    
    # Fused Knowledge (New Phase 5.1 step)
    fused_findings: list[FusedFinding]
    
    # Final Output
    intelligence_card: SafetyIntelligenceCard
    
    status: str
