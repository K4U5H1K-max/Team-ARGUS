"""
REST API Layer for Geospatial Intelligence.
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies.spatial import get_layout_engine, get_spatial_store
from app.spatial_intelligence.layout import PlantLayoutEngine
from app.spatial_intelligence.store import RedisSpatialStore
from app.spatial_intelligence.heatmap import HeatmapComposer, CompositeHeatmap, HeatmapLayer, HeatmapPoint

router = APIRouter()


@router.get("/map")
async def get_plant_map(
    layout: PlantLayoutEngine = Depends(get_layout_engine),
) -> dict[str, Any]:
    """Get the full spatial layout topology of the plant."""
    return {
        "plant_id": layout.plant_id,
        "regions": [r.model_dump() for r in layout._regions.values()]
    }


@router.get("/zones/{zone_id}")
async def get_zone_spatial(
    zone_id: str,
    layout: PlantLayoutEngine = Depends(get_layout_engine),
) -> dict[str, Any]:
    """Get the spatial bounding box for a specific zone."""
    region = layout.get_region(zone_id)
    if not region:
        raise HTTPException(status_code=404, detail="Zone spatial region not found.")
    return region.model_dump()


@router.get("/locations/{layer}")
async def get_layer_locations(
    layer: str,
    store: RedisSpatialStore = Depends(get_spatial_store),
) -> list[dict[str, Any]]:
    """Get all entities and their current coordinates in a specific layer (e.g., workers)."""
    return await store.get_all_locations("plant-1", layer)


@router.get("/proximity")
async def get_proximity(
    layer: str = Query(..., description="The spatial layer to query (e.g., workers, hazards)"),
    longitude: float = Query(...),
    latitude: float = Query(...),
    radius: float = Query(..., description="Radius to search"),
    unit: str = Query("m", description="m, km, mi, ft"),
    store: RedisSpatialStore = Depends(get_spatial_store),
) -> list[dict[str, Any]]:
    """Find all entities in a layer within a radius of a specific coordinate."""
    return await store.search_radius("plant-1", layer, longitude, latitude, radius, unit)


@router.get("/heatmaps", response_model=CompositeHeatmap)
async def get_composite_heatmap(
    layers: list[str] = Query(..., description="List of heatmap layers to compose (e.g. gas_concentration, worker_density)"),
    store: RedisSpatialStore = Depends(get_spatial_store),
) -> Any:
    """Generate a dynamic composite heatmap based on requested layers."""
    composer = HeatmapComposer()
    fetched_layers = []
    
    # In a real engine, we'd have a specific heatmap tile store.
    # For Phase 3 demo, we extract points from the requested layers directly.
    # This proves the layout and store are decoupled from digital twin models.
    for layer_name in layers:
        locations = await store.get_all_locations("plant-1", layer_name)
        points = [
            HeatmapPoint(longitude=loc["longitude"], latitude=loc["latitude"], intensity=1.0)
            for loc in locations
        ]
        fetched_layers.append(HeatmapLayer(layer_name=layer_name, points=points))
        
    weights = {name: 1.0 for name in layers}
    
    return composer.compose("plant-1", fetched_layers, weights)
