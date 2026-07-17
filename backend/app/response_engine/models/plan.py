"""
Response Plan and Evidence Models (Phase 6).
"""

from typing import Any
import uuid
import datetime
from pydantic import BaseModel, Field

from app.response_engine.models.state import ExecutionState
from app.response_engine.models.actions import BaseAction


class EvidenceBundle(BaseModel):
    """
    Immutable capture of state prior to execution.
    Critical for audits and replayability.
    """
    bundle_id: str = Field(default_factory=lambda: f"ev-{uuid.uuid4()}")
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC).isoformat())
    
    # Snapshots
    digital_twin_snapshot: dict[str, Any] = Field(default_factory=dict)
    intelligence_card: dict[str, Any] = Field(default_factory=dict)
    active_permits: list[dict[str, Any]] = Field(default_factory=list)
    worker_locations: list[dict[str, Any]] = Field(default_factory=list)


class ResponsePlan(BaseModel):
    """
    The orchestratable plan containing a DAG of actions.
    """
    plan_id: str = Field(default_factory=lambda: f"plan-{uuid.uuid4()}")
    risk_id: str
    
    priority: int = 1
    severity: str = "HIGH"
    
    state: ExecutionState = ExecutionState.PLANNED
    
    # The DAG of actions
    actions: list[BaseAction] = Field(default_factory=list)
    
    evidence_bundle: EvidenceBundle | None = None
    
    created_at: str = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC).isoformat())
    estimated_completion_ms: int = 0
    
    confidence: float = 1.0


class IncidentReport(BaseModel):
    """
    The final structured, LLM-free JSON report generated post-execution.
    """
    report_id: str = Field(default_factory=lambda: f"rep-{uuid.uuid4()}")
    plan_id: str
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC).isoformat())
    
    timeline: list[dict[str, Any]] = Field(default_factory=list)
    actions_executed: list[BaseAction] = Field(default_factory=list)
    
    people_notified: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    
    supporting_evidence_bundle_id: str
