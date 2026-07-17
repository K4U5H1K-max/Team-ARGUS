"""
Response Engine Subscriber (Phase 6).

Listens for completed SafetyIntelligenceCards and triggers the Response Orchestrator.
"""

import structlog

from app.services.risk_bus import RiskSubscriber, RiskEvent
from app.response_engine.workflow.graph import response_graph
from app.knowledge_engine.workflow.state import SafetyIntelligenceCard

logger = structlog.get_logger(__name__)


class ResponseEngineSubscriber(RiskSubscriber):
    @property
    def name(self) -> str:
        return "response_orchestration_engine"

    async def process_risk(self, event: RiskEvent) -> None:
        """
        Triggers the deterministic Response LangGraph pipeline.
        In reality, this would listen to a KnowledgeBus for the completed Card.
        """
        # Mocking the card for now to satisfy the pipeline
        card = SafetyIntelligenceCard(
            risk_id=event.risk_id,
            risk_summary=event.data.get("description", "Unknown Risk")
        )
        
        initial_state = {
            "card": card,
            "plan": None,
            "status": "init",
            "all_actions_completed": False,
            "requires_manual_approval": False,
            "report": None
        }
        
        # Run the deterministic orchestration workflow
        final_state = await response_graph.ainvoke(initial_state)
        
        if final_state.get("status") == "completed":
            report = final_state.get("report")
            if report:
                logger.info(
                    "incident_report_generated",
                    report_id=report.report_id,
                    actions_executed=len(report.actions_executed)
                )
