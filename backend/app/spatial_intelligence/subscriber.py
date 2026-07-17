"""
Geospatial Subscriber.

Listens to the ChangeSetBus, triggers the LangGraph Spatial Workflow, 
and persists the resulting spatial transactions to the RedisSpatialStore.
"""

import structlog

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.services.changeset_bus import ChangeSetSubscriber
from app.spatial_intelligence.store import RedisSpatialStore
from app.spatial_intelligence.workflow.graph import spatial_graph

logger = structlog.get_logger(__name__)


class GeospatialSubscriber(ChangeSetSubscriber):
    """
    Subscribes to DigitalTwinChangeSets to generate spatial intelligence.
    """

    def __init__(self, store: RedisSpatialStore) -> None:
        self.store = store

    @property
    def name(self) -> str:
        return "geospatial_intelligence"

    async def process_changeset(self, changeset: DigitalTwinChangeSet) -> None:
        """
        Execute the LangGraph workflow and commit the results.
        """
        initial_state = {
            "changeset": changeset,
            "spatial_updates": {},
            "spatial_removals": {},
            "hazards_detected": [],
            "heatmap_updates": [],
            "status": "init"
        }
        
        # Run the deterministic workflow (ainvoke for async execution)
        final_state = await spatial_graph.ainvoke(initial_state)
        
        # 1. Commit coordinate updates to Redis Geo Index
        plant_id = changeset.plant_id or "plant-1"
        updates = final_state.get("spatial_updates", {})
        
        for entity_id, (layer, lon, lat) in updates.items():
            await self.store.update_location(plant_id, layer, entity_id, lon, lat)
            
        # 2. In a complete Phase 3, we would also persist the heatmap_updates 
        # and hazards to the store here.
        heatmap_points = final_state.get("heatmap_updates", [])
        if heatmap_points:
            logger.debug(
                "spatial_intelligence_generated",
                changeset_id=changeset.changeset_id,
                heatmap_points=len(heatmap_points),
                hazards=len(final_state.get("hazards_detected", []))
            )
