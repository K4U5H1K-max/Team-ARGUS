"""
Universal Knowledge Graph Subscriber (Phase 7).

Subscribes to all major event buses (RiskBus, ResponseBus, ChangeSetBus) to continuously
evolve the Knowledge Graph in Neo4j.
"""

import structlog
from app.services.risk_bus import RiskSubscriber, RiskEvent
from app.services.response_bus import ResponseSubscriber, ResponseTelemetryEvent
from app.graph.service import GraphQueryService

logger = structlog.get_logger(__name__)

class GraphUniversalSubscriber(RiskSubscriber, ResponseSubscriber):
    @property
    def name(self) -> str:
        return "neo4j_graph_subscriber"

    def __init__(self):
        self.graph_service = GraphQueryService()

    async def process_risk(self, event: RiskEvent) -> None:
        """
        Translates a RiskEvent into Neo4j nodes (Risk, Zone) and relationships.
        """
        logger.debug("neo4j_ingesting_risk", risk_id=event.risk_id)
        
        query = """
        MERGE (r:Risk {id: $risk_id})
        ON CREATE SET r.type = $event_type, r.severity = $severity, r.timestamp = $timestamp
        """
        await self.graph_service.run_cypher(query, {
            "risk_id": event.risk_id,
            "event_type": event.event_type,
            "severity": event.severity,
            "timestamp": event.timestamp
        })
        
        # Link to Zone if present
        if event.affected_zone:
            link_query = """
            MATCH (r:Risk {id: $risk_id})
            MERGE (z:Zone {id: $zone_id})
            MERGE (r)-[:AFFECTED]->(z)
            """
            await self.graph_service.run_cypher(link_query, {
                "risk_id": event.risk_id,
                "zone_id": event.affected_zone
            })


    async def process_telemetry(self, event: ResponseTelemetryEvent) -> None:
        """
        Translates Response Orchestration telemetry into Neo4j Actions.
        """
        logger.debug("neo4j_ingesting_telemetry", response_id=event.response_id)
        
        query = """
        MERGE (a:Action {id: $action_id})
        ON CREATE SET a.type = $event_type, a.timestamp = $timestamp
        """
        # Simplification: Use response_id as action_id for this mock
        await self.graph_service.run_cypher(query, {
            "action_id": event.response_id,
            "event_type": event.event_type,
            "timestamp": event.timestamp
        })
