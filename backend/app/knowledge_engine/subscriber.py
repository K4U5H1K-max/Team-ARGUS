"""
Knowledge Engine Subscriber.

Listens to the RiskBus (Phase 4), and triggers the Knowledge Intelligence 
LangGraph pipeline to enrich the detected risk with historical and regulatory 
context (Phase 5).
"""

import structlog

from app.services.risk_bus import RiskSubscriber, RiskEvent
from app.knowledge_engine.workflow.graph import knowledge_graph

logger = structlog.get_logger(__name__)


class KnowledgeEngineSubscriber(RiskSubscriber):
    @property
    def name(self) -> str:
        return "knowledge_intelligence_engine"

    async def process_risk(self, event: RiskEvent) -> None:
        """
        Triggers the deterministic LangGraph pipeline to generate a SafetyIntelligenceCard.
        """
        initial_state = {
            "risk_event": event,
            "search_queries": [],
            "search_filters": {},
            "retrieved_documents": [],
            "extracted_knowledge": [],
            "status": "init"
        }
        
        # Run the deterministic workflow
        final_state = await knowledge_graph.ainvoke(initial_state)
        
        card = final_state.get("intelligence_card")
        if card:
            logger.info(
                "knowledge_card_generated",
                risk_id=card.risk_id,
                similar_incidents=len(card.similar_incidents),
                violated_clauses=len(card.violated_clauses)
            )
            # In a full system, this would publish the card to a KnowledgeBus or 
            # WebSockets directly for the UI to render.
