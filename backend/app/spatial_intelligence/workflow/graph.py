"""
LangGraph Workflow Orchestrator.

Defines the state graph and deterministic Python nodes (Agents) that process the 
DigitalTwinChangeSet concurrently and merge the results into a spatial transaction.
"""

from typing import Any
import structlog
from langgraph.graph import StateGraph, START, END

from app.spatial_intelligence.heatmap import HeatmapPoint
from app.spatial_intelligence.workflow.state import SpatialState

logger = structlog.get_logger(__name__)


# ---------------------------------------------------------------------------
# Workflow Nodes (Agents)
# ---------------------------------------------------------------------------

def changeset_parser(state: SpatialState) -> dict[str, Any]:
    """Extracts base coordinate movements from the changeset."""
    updates = {}
    for change in state["changeset"].changes:
        payload = change.payload
        # Look for coordinate fields directly or in telemetry
        lon = payload.get("longitude")
        lat = payload.get("latitude")
        
        if lon is None or lat is None:
            # Fallback for telemetry/parameters
            params = payload.get("parameters", {})
            lon = params.get("longitude")
            lat = params.get("latitude")

        if lon is not None and lat is not None:
            layer = f"{change.entity_type.lower()}s"
            updates[change.entity_id] = (layer, float(lon), float(lat))
            
    return {"spatial_updates": updates, "status": "parsed"}


def worker_agent(state: SpatialState) -> dict[str, Any]:
    """Analyzes worker movements."""
    heatmap_updates = []
    
    for entity_id, (layer, lon, lat) in state.get("spatial_updates", {}).items():
        if layer == "workers":
            # Add a worker density point
            heatmap_updates.append(("worker_density", HeatmapPoint(longitude=lon, latitude=lat, intensity=1.0)))
            
    return {"heatmap_updates": heatmap_updates}


def machine_agent(state: SpatialState) -> dict[str, Any]:
    """Analyzes machine stress/vibration."""
    heatmap_updates = []
    
    for change in state["changeset"].changes:
        if change.entity_type == "Machine":
            params = change.payload.get("parameters", {})
            stress = params.get("stress_level", 0.0)
            
            # Find coordinates if it moved or we know them
            coords = state.get("spatial_updates", {}).get(change.entity_id)
            if coords and stress > 50.0:
                _, lon, lat = coords
                heatmap_updates.append(("equipment_stress", HeatmapPoint(longitude=lon, latitude=lat, intensity=stress)))
                
    return {"heatmap_updates": heatmap_updates}


def hazard_agent(state: SpatialState) -> dict[str, Any]:
    """Detects hazards based on sensor readings (e.g., Gas)."""
    heatmap_updates = []
    hazards = []
    
    for change in state["changeset"].changes:
        if change.entity_type == "Sensor":
            typ = change.payload.get("sensor_type")
            val = change.payload.get("current_value")
            
            coords = state.get("spatial_updates", {}).get(change.entity_id)
            if coords and typ == "gas" and val is not None and val > 10.0:
                _, lon, lat = coords
                heatmap_updates.append(("gas_concentration", HeatmapPoint(longitude=lon, latitude=lat, intensity=float(val))))
                hazards.append(f"High gas detected at {lon}, {lat} by {change.entity_id}")
                
    return {"heatmap_updates": heatmap_updates, "hazards_detected": hazards}


def spatial_merger(state: SpatialState) -> dict[str, Any]:
    """Reconciles the results of parallel agents."""
    return {"status": "merged"}


# ---------------------------------------------------------------------------
# Graph Construction
# ---------------------------------------------------------------------------

def create_spatial_workflow() -> StateGraph:
    """Builds and compiles the deterministic Spatial Intelligence StateGraph."""
    workflow = StateGraph(SpatialState)
    
    workflow.add_node("parser", changeset_parser)
    workflow.add_node("worker", worker_agent)
    workflow.add_node("machine", machine_agent)
    workflow.add_node("hazard", hazard_agent)
    workflow.add_node("merger", spatial_merger)
    
    # 1. Parse coordinates
    workflow.add_edge(START, "parser")
    
    # 2. Parallel processing by specialized agents
    workflow.add_edge("parser", "worker")
    workflow.add_edge("parser", "machine")
    workflow.add_edge("parser", "hazard")
    
    # 3. Merge outputs
    workflow.add_edge("worker", "merger")
    workflow.add_edge("machine", "merger")
    workflow.add_edge("hazard", "merger")
    
    workflow.add_edge("merger", END)
    
    return workflow.compile()

# Module level compiled graph
spatial_graph = create_spatial_workflow()
