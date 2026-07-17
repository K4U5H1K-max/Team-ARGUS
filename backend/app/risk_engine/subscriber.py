"""
Risk Engine Subscriber.

Listens to DigitalTwinChangeSets (after Geospatial Intelligence has updated)
and triggers the LangGraph Risk Pipeline.
"""

import structlog

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.services.changeset_bus import ChangeSetSubscriber
from app.risk_engine.workflow.graph import risk_graph
from app.risk_engine.evidence.graph import ReasoningGraph

logger = structlog.get_logger(__name__)


class RiskEngineSubscriber(ChangeSetSubscriber):
    @property
    def name(self) -> str:
        return "compound_risk_engine"

    async def process_changeset(self, changeset: DigitalTwinChangeSet) -> None:
        """
        Initialize the ReasoningGraph and execute the Risk LangGraph workflow.
        """
        initial_state = {
            "reasoning_graph": ReasoningGraph(changeset=changeset),
            "status": "init"
        }
        
        # Run the deterministic workflow
        final_state = await risk_graph.ainvoke(initial_state)
        
        logger.debug(
            "risk_engine_cycle_complete",
            changeset_id=changeset.changeset_id,
            triggered_conditions=len(final_state["reasoning_graph"].triggered_conditions)
        )
