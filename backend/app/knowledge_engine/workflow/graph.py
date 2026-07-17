"""
LangGraph Workflow Orchestrator for the Knowledge Intelligence Engine.

Defines the deterministic StateGraph that processes RiskEvents to build 
a SafetyIntelligenceCard without relying on an LLM for decision making.
"""

from typing import Any
import structlog
import uuid
from langgraph.graph import StateGraph, START, END

from app.knowledge_engine.workflow.state import (
    KnowledgeState, 
    ExtractedKnowledge,
    FusedFinding,
    ComplianceViolation,
    HistoricalSimilarity,
    SafetyIntelligenceCard
)

logger = structlog.get_logger(__name__)


# ---------------------------------------------------------------------------
# Workflow Nodes
# ---------------------------------------------------------------------------

async def knowledge_retrieval_planner(state: KnowledgeState) -> dict[str, Any]:
    """Analyzes the RiskEvent to formulate a search strategy and filters."""
    event = state["risk_event"]
    
    queries = [event.data.get("description", "")]
    
    filters = {}
    if event.affected_zone:
        filters["zone_id"] = event.affected_zone
        
    return {
        "search_queries": queries,
        "search_filters": filters,
        "status": "planned"
    }


async def hybrid_retrieval(state: KnowledgeState) -> dict[str, Any]:
    """Combines semantic pgvector search, BM25, and metadata filtering."""
    # Simulation: Retrieve Incident, OISD, and SOP.
    docs = [
        {"id": "doc-incident-1", "type": "Historical Incidents", "content": "Gas explosion during hot work."},
        {"id": "doc-oisd-1", "type": "OISD Clauses", "content": "OISD-STD-105: No hot work near gas. Stop work immediately."},
        {"id": "doc-sop-1", "type": "SOPs", "content": "SOP-12: Halting hot work is required if gas > 10% LEL."}
    ]
    return {"retrieved_documents": docs, "status": "retrieved"}


async def knowledge_extraction(state: KnowledgeState) -> dict[str, Any]:
    """Deterministically extracts structured fields from retrieved documents."""
    extracted = []
    for doc in state["retrieved_documents"]:
        if doc["type"] == "OISD Clauses":
            extracted.append(ExtractedKnowledge(
                document_id=doc["id"],
                source_type=doc["type"],
                title="OISD Standard",
                extracted_text=doc["content"],
                applicable_regulations=["OISD-STD-105"],
                recommended_actions=["Stop Hot Work"] # Immediate operational
            ))
        elif doc["type"] == "SOPs":
            extracted.append(ExtractedKnowledge(
                document_id=doc["id"],
                source_type=doc["type"],
                title="Standard Operating Procedure",
                extracted_text=doc["content"],
                recommended_actions=["Stop Hot Work"] # Same recommendation as OISD
            ))
        elif doc["type"] == "Historical Incidents":
            extracted.append(ExtractedKnowledge(
                document_id=doc["id"],
                source_type=doc["type"],
                title="Incident #442",
                extracted_text=doc["content"],
                root_causes=["Ignored gas alarms"],
                preventive_measures=["Install interlocked ventilation"] # Structural/Systemic
            ))
    return {"extracted_knowledge": extracted, "status": "extracted"}


async def knowledge_fusion(state: KnowledgeState) -> dict[str, Any]:
    """Fuses duplicate extractions into single findings with multiple sources."""
    extracted = state["extracted_knowledge"]
    fused_findings: dict[str, FusedFinding] = {}

    # Helper to fuse items
    def fuse_items(items: list[str], finding_type: str, doc_id: str):
        for item in items:
            key = f"{finding_type}:{item.lower().strip()}"
            if key not in fused_findings:
                fused_findings[key] = FusedFinding(
                    finding_id=f"finding-{uuid.uuid4()}",
                    finding_type=finding_type,
                    description=item,
                    supporting_document_ids=[doc_id]
                )
            else:
                if doc_id not in fused_findings[key].supporting_document_ids:
                    fused_findings[key].supporting_document_ids.append(doc_id)

    for ex in extracted:
        fuse_items(ex.root_causes, "Root Cause", ex.document_id)
        fuse_items(ex.preventive_measures, "Preventive Measure", ex.document_id)
        fuse_items(ex.recommended_actions, "Recommended Action", ex.document_id)
        fuse_items(ex.applicable_regulations, "Regulation", ex.document_id)

    return {"fused_findings": list(fused_findings.values()), "status": "fused"}


async def knowledge_ranking(state: KnowledgeState) -> dict[str, Any]:
    """Ranks fused knowledge and extractions based on multi-factor context."""
    # In a full implementation, sort the fused_findings by authority and relevance.
    return {"status": "ranked"}


async def pattern_matching(state: KnowledgeState) -> dict[str, Any]:
    """Calculates weighted similarity across 5 dimensions against historical incidents."""
    card = state.get("intelligence_card")
    if not card:
        card = SafetyIntelligenceCard(
            risk_id=state["risk_event"].risk_id,
            risk_summary=state["risk_event"].data.get("description", "Unknown Risk")
        )
    
    # Simulation: Weighted pattern matching
    spatial = 0.92
    temporal = 0.83
    equipment = 0.96
    hazard = 1.0
    sequence = 0.88
    
    overall = (spatial * 0.15) + (temporal * 0.10) + (equipment * 0.25) + (hazard * 0.35) + (sequence * 0.15)

    card.historical_similarity.append(HistoricalSimilarity(
        incident_id="incident-442",
        description="Gas explosion during hot work.",
        spatial_similarity=spatial,
        temporal_similarity=temporal,
        equipment_similarity=equipment,
        hazard_similarity=hazard,
        sequence_similarity=sequence,
        overall_similarity=overall
    ))
    
    return {"intelligence_card": card, "status": "pattern_matched"}


async def compliance_engine(state: KnowledgeState) -> dict[str, Any]:
    """Evaluates rules deterministically and attaches precise graph IDs."""
    card = state["intelligence_card"]
    
    for finding in state["fused_findings"]:
        if finding.finding_type == "Regulation" and "OISD-STD-105" in finding.description:
            if "hot work" in card.risk_summary.lower():
                card.compliance_report.append(ComplianceViolation(
                    violation_id=f"viol-{uuid.uuid4()}",
                    regulation_id="reg-oisd-105",
                    clause_id="clause-hw-1",
                    description="Active hot work near rising gas levels.",
                    supporting_document_ids=finding.supporting_document_ids
                ))
    
    return {"intelligence_card": card, "status": "compliance_checked"}


async def knowledge_insight_builder(state: KnowledgeState) -> dict[str, Any]:
    """Synthesizes all structured knowledge into the Expanded SafetyIntelligenceCard."""
    card = state["intelligence_card"]
    
    stats = {}
    
    for doc in state["retrieved_documents"]:
        card.knowledge_sources.append(doc["id"])
        stats[doc["type"]] = stats.get(doc["type"], 0) + 1
        
    for finding in state["fused_findings"]:
        if finding.finding_type == "Regulation":
            card.applicable_regulations.append(finding)
        elif finding.finding_type == "Root Cause":
            card.root_causes.append(finding)
        elif finding.finding_type == "Preventive Measure":
            card.preventive_measures.append(finding)
        elif finding.finding_type == "Recommended Action":
            card.recommended_actions.append(finding)

    card.multi_collection_statistics = stats
    
    card.confidence_breakdown = {
        "pattern_matching": 0.93,
        "compliance": 1.0,
        "extraction": 0.85
    }
    
    # Deduplicate sources
    card.knowledge_sources = list(set(card.knowledge_sources))
    
    return {"intelligence_card": card, "status": "card_built"}


# ---------------------------------------------------------------------------
# Graph Construction
# ---------------------------------------------------------------------------

def create_knowledge_workflow() -> StateGraph:
    """Builds the Knowledge Intelligence LangGraph."""
    workflow = StateGraph(KnowledgeState)
    
    workflow.add_node("planner", knowledge_retrieval_planner)
    workflow.add_node("retrieval", hybrid_retrieval)
    workflow.add_node("extraction", knowledge_extraction)
    workflow.add_node("fusion", knowledge_fusion)
    workflow.add_node("ranking", knowledge_ranking)
    workflow.add_node("pattern_matching", pattern_matching)
    workflow.add_node("compliance", compliance_engine)
    workflow.add_node("insight_builder", knowledge_insight_builder)
    
    # Sequential Pipeline
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "retrieval")
    workflow.add_edge("retrieval", "extraction")
    workflow.add_edge("extraction", "fusion")
    workflow.add_edge("fusion", "ranking")
    workflow.add_edge("ranking", "pattern_matching")
    workflow.add_edge("pattern_matching", "compliance")
    workflow.add_edge("compliance", "insight_builder")
    workflow.add_edge("insight_builder", END)
    
    return workflow.compile()


knowledge_graph = create_knowledge_workflow()
