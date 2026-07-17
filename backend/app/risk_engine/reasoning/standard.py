"""
Standard Reasoners.

Basic entity-specific reasoners that extract structured `Evidence` from 
incoming changes.
"""

from app.risk_engine.evidence.graph import ReasoningGraph, Evidence


class WorkerReasoner:
    async def process(self, graph: ReasoningGraph) -> None:
        for change in graph.changeset.changes:
            if change.entity_type == "Worker":
                graph.add_evidence(Evidence(
                    source="worker_location",
                    timestamp=graph.changeset.timestamp,
                    confidence=0.9,
                    data={"worker_id": change.entity_id, **change.payload}
                ))


class MachineReasoner:
    async def process(self, graph: ReasoningGraph) -> None:
        for change in graph.changeset.changes:
            if change.entity_type == "Machine":
                graph.add_evidence(Evidence(
                    source="scada",
                    timestamp=graph.changeset.timestamp,
                    confidence=0.95,
                    data={"machine_id": change.entity_id, **change.payload}
                ))


class PermitReasoner:
    async def process(self, graph: ReasoningGraph) -> None:
        for change in graph.changeset.changes:
            if change.entity_type == "Permit":
                status = change.payload.get("status")
                if status == "active":
                    graph.add_evidence(Evidence(
                        source="ptw_system",
                        timestamp=graph.changeset.timestamp,
                        confidence=1.0,
                        data={"permit_id": change.entity_id, **change.payload}
                    ))


class SensorReasoner:
    async def process(self, graph: ReasoningGraph) -> None:
        for change in graph.changeset.changes:
            if change.entity_type == "Sensor":
                graph.add_evidence(Evidence(
                    source="iot",
                    timestamp=graph.changeset.timestamp,
                    confidence=0.85,
                    data={"sensor_id": change.entity_id, **change.payload}
                ))
