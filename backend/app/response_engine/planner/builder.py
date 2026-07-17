"""
Response Planner (Phase 6).

Consumes a SafetyIntelligenceCard and outputs a deterministic ResponsePlan.
"""

from app.knowledge_engine.workflow.state import SafetyIntelligenceCard
from app.response_engine.models.plan import ResponsePlan
from app.response_engine.workflows.templates import build_explosion_workflow

class ResponsePlanner:
    def build_plan(self, card: SafetyIntelligenceCard) -> ResponsePlan:
        """
        Deterministically selects a workflow based on the risk profile.
        """
        # Determine severity and priority from card confidence/history
        severity = "CRITICAL" if card.confidence > 0.8 else "HIGH"
        priority = 1 if severity == "CRITICAL" else 2
        
        # Extract zone context
        zone_id = card.affected_zones[0] if card.affected_zones else None
        
        # In a full system, this would route to different DAG builders
        # based on card.risk_summary. We simulate Explosion.
        actions = build_explosion_workflow(zone_id)
        
        plan = ResponsePlan(
            risk_id=card.risk_id,
            priority=priority,
            severity=severity,
            actions=actions,
            estimated_completion_ms=120000, # 2 mins max timeout
            confidence=card.confidence
        )
        return plan
