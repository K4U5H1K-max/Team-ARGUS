"""
Relationship Reasoning Module.

Evaluates semantic / logical connections between entities.
(e.g., Worker -> AssignedTo -> Permit -> AppliesTo -> Zone)
Designed to be an abstraction layer for a future Graph DB (Neo4j).
"""

from app.risk_engine.evidence.graph import ReasoningGraph, KnowledgeRelationship


class RelationshipReasoner:
    """
    Evaluates semantic relationships.
    """
    async def process(self, graph: ReasoningGraph) -> None:
        """
        Extract and assert relationships from the changeset data.
        """
        for change in graph.changeset.changes:
            payload = change.payload
            
            # Maintenance -> Machine
            if change.entity_type == "Maintenance":
                machine_id = payload.get("machine_id")
                if machine_id:
                    graph.add_knowledge(KnowledgeRelationship(
                        subject_id=change.entity_id,
                        relation="MAINTAINS",
                        target_id=machine_id
                    ))
                    
            # Permit -> Zone
            elif change.entity_type == "Permit":
                zone_id = payload.get("zone_id")
                if zone_id:
                    graph.add_knowledge(KnowledgeRelationship(
                        subject_id=change.entity_id,
                        relation="APPLIES_TO",
                        target_id=zone_id
                    ))
                    
            # Worker -> Zone
            elif change.entity_type == "Worker":
                zone_id = payload.get("zone_id")
                if zone_id:
                    graph.add_knowledge(KnowledgeRelationship(
                        subject_id=change.entity_id,
                        relation="LOCATED_IN",
                        target_id=zone_id
                    ))
