"""
LangGraph State Definition.

Defines the state object passed through the spatial workflow.
"""

import operator
from typing import Annotated, Any, TypedDict

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.spatial_intelligence.heatmap import HeatmapPoint


def merge_dicts(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Merge two dictionaries, favoring keys in b."""
    res = a.copy()
    res.update(b)
    return res


def append_list(a: list[Any], b: list[Any]) -> list[Any]:
    """Append items to a list."""
    return a + b


class SpatialState(TypedDict):
    """
    State object managed by LangGraph.
    Uses Annotated fields with reducers to safely aggregate parallel agent outputs.
    """
    
    # Input
    changeset: DigitalTwinChangeSet
    
    # Processed coordinate changes: entity_id -> (layer, longitude, latitude)
    spatial_updates: Annotated[dict[str, tuple[str, float, float]], merge_dicts]
    
    # Removals: entities that left the tracking area
    spatial_removals: Annotated[dict[str, str], merge_dicts] # entity_id -> layer
    
    # Hazard assessments from the hazard/permit agents
    hazards_detected: Annotated[list[str], append_list]
    
    # Points to add to dynamic heatmap layers
    heatmap_updates: Annotated[list[tuple[str, HeatmapPoint]], append_list]
    
    # Final status
    status: str
