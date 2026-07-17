"""
Graph Traversal Explorer (ARGUS Intelligence Center).

Provides UI-ready node-by-node traversal paths explaining Graph intelligence.
"""

from typing import Any

class GraphTraversalExplorer:
    def get_traversal_path(self, start_node_id: str, depth: int = 3) -> dict[str, Any]:
        """
        Returns a structured traversal path for the frontend graph viewer.
        """
        return {
            "start_node": start_node_id,
            "path": [
                {"node": "Worker W18", "edge": "ASSIGNED_TO", "target": "Permit P11"},
                {"node": "Permit P11", "edge": "LOCATED_IN", "target": "Zone Z3"},
                {"node": "Zone Z3", "edge": "MONITORED_BY", "target": "Sensor G14"},
                {"node": "Sensor G14", "edge": "TRIGGERED", "target": "CompoundRisk R4"}
            ]
        }
