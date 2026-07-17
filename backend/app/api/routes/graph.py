"""
Knowledge Graph REST APIs (Phase 7).
"""

from typing import Any
from fastapi import APIRouter
from app.graph.service import GraphQueryService

router = APIRouter()
graph_service = GraphQueryService()


@router.get("/node/{node_id}")
async def get_node(node_id: str) -> dict[str, Any]:
    node = await graph_service.get_node_by_id(node_id)
    return node or {"error": "Node not found"}


@router.get("/impact/{zone_id}")
async def get_zone_impact(zone_id: str) -> list[dict[str, Any]]:
    """Returns the blast radius of connected entities."""
    return await graph_service.get_blast_radius(zone_id)


@router.get("/incident/{incident_id}/lineage")
async def get_incident_lineage(incident_id: str) -> list[dict[str, Any]]:
    return await graph_service.get_incident_lineage(incident_id)
