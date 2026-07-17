"""
Spatial Reasoning Module.

Queries the Spatial Intelligence Engine (Phase 3) to determine proximity,
collisions, and area density. Never duplicates spatial calculation logic.
"""

from app.risk_engine.evidence.graph import ReasoningGraph, SpatialRelationship
from app.spatial_intelligence.store import RedisSpatialStore


class SpatialReasoner:
    """
    Evaluates physical proximity and location boundaries using the SpatialStore.
    """
    def __init__(self, store: RedisSpatialStore) -> None:
        self.store = store

    async def process(self, graph: ReasoningGraph) -> None:
        """
        Analyze coordinate changes to find hazards or personnel nearby.
        """
        plant_id = graph.changeset.plant_id or "plant-1"
        
        for change in graph.changeset.changes:
            # Check if this entity has coordinates
            lon = change.payload.get("longitude")
            lat = change.payload.get("latitude")
            
            if lon is not None and lat is not None:
                lon = float(lon)
                lat = float(lat)
                
                # If a worker moves, see if they are near hazards
                if change.entity_type == "Worker":
                    hazards = await self.store.search_radius(
                        plant_id=plant_id,
                        layer="sensors",  # Assuming hazardous sensors are in 'sensors' layer
                        longitude=lon,
                        latitude=lat,
                        radius=20.0,      # 20 meters
                        unit="m"
                    )
                    
                    for hz in hazards:
                        graph.add_spatial(SpatialRelationship(
                            subject_id=change.entity_id,
                            relation="NEAR",
                            target_id=hz["entity_id"],
                            distance=hz["distance"]
                        ))
                
                # If a hazard is emitted, see if workers are near
                elif change.entity_type == "Sensor":
                    workers = await self.store.search_radius(
                        plant_id=plant_id,
                        layer="workers",
                        longitude=lon,
                        latitude=lat,
                        radius=50.0,
                        unit="m"
                    )
                    
                    for w in workers:
                        graph.add_spatial(SpatialRelationship(
                            subject_id=w["entity_id"],
                            relation="NEAR",
                            target_id=change.entity_id,
                            distance=w["distance"]
                        ))
