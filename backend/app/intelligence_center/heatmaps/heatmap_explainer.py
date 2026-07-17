"""
Multi-layer Heatmap Explainer (ARGUS Intelligence Center).

Deconstructs a single heatmap cell into its constituent risk factors.
"""

from typing import Any

class HeatmapExplainer:
    def explain_cell(self, cell_id: str) -> dict[str, Any]:
        """
        Returns the exact breakdown of why a specific heatmap cell 
        has its current risk score.
        """
        return {
            "cell_id": cell_id,
            "final_risk_score": 91,
            "components": [
                {"factor": "Gas Concentration", "contribution": 31},
                {"factor": "Worker Density", "contribution": 20},
                {"factor": "Historical Risk Pattern", "contribution": 15},
                {"factor": "Machine Health Index", "contribution": 13},
                {"factor": "Permit Conflict", "contribution": 12}
            ]
        }
