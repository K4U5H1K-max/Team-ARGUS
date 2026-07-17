"""
Cypher Query Layer for the Knowledge Graph (Phase 7).
"""

from typing import Any
import structlog

from app.graph.connection import neo4j_manager

logger = structlog.get_logger(__name__)

class GraphQueryService:
    async def run_cypher(self, query: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Runs a raw Cypher query and returns the results."""
        if not neo4j_manager.driver:
            logger.warning("neo4j_not_connected")
            return []
            
        async with neo4j_manager.driver.session() as session:
            result = await session.run(query, parameters or {})
            records = await result.data()
            return records

    async def get_node_by_id(self, node_id: str) -> dict[str, Any] | None:
        query = """
        MATCH (n {id: $id})
        RETURN n
        """
        results = await self.run_cypher(query, {"id": node_id})
        return results[0]["n"] if results else None

    async def get_blast_radius(self, zone_id: str) -> list[dict[str, Any]]:
        """
        Finds all Workers, Permits, and Machines within a 2-hop radius of a zone hazard.
        """
        query = """
        MATCH (z:Zone {id: $zone_id})-[*1..2]-(connected)
        WHERE 'Worker' IN labels(connected) OR 'Permit' IN labels(connected) OR 'Machine' IN labels(connected)
        RETURN connected
        """
        return await self.run_cypher(query, {"zone_id": zone_id})
        
    async def get_incident_lineage(self, incident_id: str) -> list[dict[str, Any]]:
        """
        Traces back from an Incident Report to the root cause.
        """
        query = """
        MATCH path = (i:IncidentReport {id: $incident_id})-[:DERIVED_FROM*]->(root)
        RETURN nodes(path) AS lineage
        """
        return await self.run_cypher(query, {"incident_id": incident_id})
