"""
Plant Layout Engine.

Provides geometric definitions, logical bounding boxes, hazard areas, and safe zones 
for the industrial plant topology.

This serves as the baseline environment that dynamic spatial data is mapped onto.
"""

from typing import Any
from pydantic import BaseModel, Field


class Coordinate(BaseModel):
    longitude: float
    latitude: float


class BoundingBox(BaseModel):
    min_lon: float
    min_lat: float
    max_lon: float
    max_lat: float

    def contains(self, lon: float, lat: float) -> bool:
        return self.min_lon <= lon <= self.max_lon and self.min_lat <= lat <= self.max_lat


class PlantLayoutRegion(BaseModel):
    """A logical region within the plant layout (e.g. Zone, Building, Hazard Area)."""
    region_id: str
    name: str
    region_type: str = Field(..., description="E.g., 'building', 'zone', 'hazard', 'safe_area'")
    bounding_box: BoundingBox
    metadata: dict[str, Any] = Field(default_factory=dict)


class PlantLayoutEngine:
    """
    Maintains the static topology and layout of the plant.
    Provides methods to perform geometric point-in-polygon (or bbox) lookups.
    """

    def __init__(self, plant_id: str) -> None:
        self.plant_id = plant_id
        # In a real system, this might be loaded from a database or geojson.
        # For Phase 3, we initialize it as an in-memory layout matrix.
        self._regions: dict[str, PlantLayoutRegion] = {}

    def add_region(self, region: PlantLayoutRegion) -> None:
        self._regions[region.region_id] = region

    def get_region(self, region_id: str) -> PlantLayoutRegion | None:
        return self._regions.get(region_id)

    def get_regions_by_type(self, region_type: str) -> list[PlantLayoutRegion]:
        return [r for r in self._regions.values() if r.region_type == region_type]

    def find_regions_containing(self, longitude: float, latitude: float) -> list[PlantLayoutRegion]:
        """Find all logical regions that contain a specific coordinate."""
        containing = []
        for region in self._regions.values():
            if region.bounding_box.contains(longitude, latitude):
                containing.append(region)
        return containing
