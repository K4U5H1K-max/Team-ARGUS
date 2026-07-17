"""
Heatmap Engine.

Generates independent spatial layers (gas concentration, worker density, etc.) 
and composites them dynamically into configurable spatial heatmaps.
"""

from typing import Any
from pydantic import BaseModel


class HeatmapPoint(BaseModel):
    longitude: float
    latitude: float
    intensity: float


class HeatmapLayer(BaseModel):
    layer_name: str
    points: list[HeatmapPoint]


class CompositeHeatmap(BaseModel):
    plant_id: str
    zone_id: str | None = None
    composite_points: list[HeatmapPoint]


class HeatmapComposer:
    """
    Combines individual heatmap layers using dynamic weighting to create a unified view.
    """

    def __init__(self) -> None:
        pass

    def compose(
        self,
        plant_id: str,
        layers: list[HeatmapLayer],
        weights: dict[str, float],
        zone_id: str | None = None,
    ) -> CompositeHeatmap:
        """
        Merge multiple layers based on coordinate proximity and weight.
        
        Args:
            plant_id: The plant the heatmap belongs to.
            layers: List of independent HeatmapLayer objects.
            weights: Dict mapping layer names to their multiplier.
            zone_id: Optional zone to restrict the heatmap.
            
        Returns:
            A single CompositeHeatmap.
        """
        # A simple grid-based accumulation strategy (1 decimal place ~ 11km, 
        # 4 decimal places ~ 11m, 5 decimal places ~ 1.1m)
        grid_precision = 4
        
        composite_grid: dict[tuple[float, float], float] = {}

        for layer in layers:
            weight = weights.get(layer.layer_name, 1.0)
            for pt in layer.points:
                # Snap to grid
                grid_lon = round(pt.longitude, grid_precision)
                grid_lat = round(pt.latitude, grid_precision)
                
                coord = (grid_lon, grid_lat)
                if coord not in composite_grid:
                    composite_grid[coord] = 0.0
                
                # Apply weight
                composite_grid[coord] += pt.intensity * weight

        # Convert back to HeatmapPoints
        composite_points = [
            HeatmapPoint(longitude=lon, latitude=lat, intensity=intensity)
            for (lon, lat), intensity in composite_grid.items()
        ]

        # In a real engine, we'd also run a smoothing or KDE algorithm here.

        return CompositeHeatmap(
            plant_id=plant_id,
            zone_id=zone_id,
            composite_points=composite_points,
        )
