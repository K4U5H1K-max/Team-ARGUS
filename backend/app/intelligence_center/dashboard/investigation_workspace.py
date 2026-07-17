"""
Investigation Workspace Aggregator (ARGUS Intelligence Center).

The crown jewel of Phase 7.5. It fetches data from every subsystem and builds
one massive, highly structured payload for the frontend investigation UI.
"""

from typing import Any
from app.intelligence_center.evidence.evidence_explorer import EvidenceExplorer
from app.intelligence_center.decisions.decision_tree import DecisionTreeExplorer
from app.intelligence_center.confidence.confidence_evolution import ConfidenceEvolutionExplorer
from app.intelligence_center.graph.graph_traversal import GraphTraversalExplorer
from app.intelligence_center.metrics.ai_metrics import AIMetricsEngine
from app.intelligence_center.health.ai_health import AIHealthMonitor

class InvestigationWorkspace:
    def __init__(self):
        self.evidence = EvidenceExplorer()
        self.decisions = DecisionTreeExplorer()
        self.confidence = ConfidenceEvolutionExplorer()
        self.graph = GraphTraversalExplorer()
        self.metrics = AIMetricsEngine()
        self.health = AIHealthMonitor()

    def get_workspace_payload(self, risk_id: str) -> dict[str, Any]:
        """
        Fuses all AI explanation layers into a single response.
        """
        return {
            "investigation_id": f"INV-{risk_id}",
            "summary": {
                "status": "RESOLVED",
                "peak_confidence": 0.98,
                "ai_metrics": self.metrics.get_ai_metrics(),
                "ai_health": self.health.get_ai_health()
            },
            "evidence": self.evidence.get_evidence_trace(risk_id),
            "decision_tree": self.decisions.get_decision_tree(risk_id),
            "confidence_evolution": self.confidence.get_confidence_timeline(risk_id),
            "graph_context": self.graph.get_traversal_path(risk_id)
        }
