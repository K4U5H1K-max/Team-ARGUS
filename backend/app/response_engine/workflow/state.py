"""
LangGraph State for Response Orchestration (Phase 6).
"""

from typing import TypedDict
from app.knowledge_engine.workflow.state import SafetyIntelligenceCard
from app.response_engine.models.plan import ResponsePlan, IncidentReport


class ResponseState(TypedDict):
    """
    Tracks the execution of a ResponsePlan through the deterministic DAG.
    """
    card: SafetyIntelligenceCard
    plan: ResponsePlan | None
    
    # State flags
    status: str
    all_actions_completed: bool
    requires_manual_approval: bool
    
    report: IncidentReport | None
