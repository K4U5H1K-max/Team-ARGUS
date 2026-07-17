"""
Spatial Intelligence Store.

Leverages Redis Geospatial (GEOADD, GEOSEARCH, etc.) to store and query the 
physical coordinates of entities, enabling fast nearest-neighbor and radius lookups.
"""

from typing import Any

from redis.asyncio import Redis


class RedisSpatialStore:
    """
    Manages continuous spatial state and provides geospatial query capabilities.
    """

    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    def _get_geo_key(self, plant_id: str, layer: str) -> str:
        """Get the Redis key for a specific spatial layer within a plant."""
        return f"spatial:{plant_id}:{layer}"

    async def update_location(
        self, plant_id: str, layer: str, entity_id: str, longitude: float, latitude: float
    ) -> None:
        """
        Update the geospatial index for an entity.
        
        Args:
            plant_id: ID of the plant.
            layer: The spatial layer (e.g. "workers", "sensors", "hazards").
            entity_id: The ID of the entity.
            longitude: Longitude coordinate.
            latitude: Latitude coordinate.
        """
        key = self._get_geo_key(plant_id, layer)
        # GEOADD key [NX|XX] [CH] longitude latitude member [longitude latitude member ...]
        # Note: We pass positional arguments to geoadd, not a single list/tuple
        await self.redis.geoadd(key, (longitude, latitude, entity_id))

    async def remove_location(self, plant_id: str, layer: str, entity_id: str) -> None:
        """Remove an entity from the geospatial index."""
        key = self._get_geo_key(plant_id, layer)
        await self.redis.zrem(key, entity_id)

    async def get_location(self, plant_id: str, layer: str, entity_id: str) -> tuple[float, float] | None:
        """Get the specific coordinates of an entity."""
        key = self._get_geo_key(plant_id, layer)
        result = await self.redis.geopos(key, entity_id)
        if result and result[0]:
            # geopos returns a list of (longitude, latitude) tuples or None
            lon, lat = result[0]
            return float(lon), float(lat)
        return None

    async def search_radius(
        self, plant_id: str, layer: str, longitude: float, latitude: float, radius: float, unit: str = "m"
    ) -> list[dict[str, Any]]:
        """
        Find all entities within a given radius.
        
        Args:
            plant_id: ID of the plant.
            layer: The spatial layer to search.
            longitude: Center longitude.
            latitude: Center latitude.
            radius: Radius distance.
            unit: Unit of measurement ("m", "km", "mi", "ft").
            
        Returns:
            List of dicts containing entity_id, distance, and coordinates.
        """
        key = self._get_geo_key(plant_id, layer)
        # GEOSEARCH key [FROMMEMBER member] [FROMLONLAT longitude latitude]
        # [BYRADIUS radius unit] [BYBOX width height unit] [ASC|DESC] [COUNT count [ANY]]
        # [WITHCOORD] [WITHDIST] [WITHHASH]
        # redis-py supports geosearch, we use passing kwargs
        results = await self.redis.geosearch(
            key,
            longitude=longitude,
            latitude=latitude,
            radius=radius,
            unit=unit,
            withdist=True,
            withcoord=True,
            sort="ASC"
        )
        
        parsed = []
        for member, distance, (lon, lat) in results:
            parsed.append({
                "entity_id": member.decode("utf-8") if isinstance(member, bytes) else member,
                "distance": distance,
                "longitude": lon,
                "latitude": lat
            })
        return parsed

    async def get_all_locations(self, plant_id: str, layer: str) -> list[dict[str, Any]]:
        """
        Retrieve all entities and their coordinates in a specific layer.
        Since Redis stores GEO as Sorted Sets, we can use ZRANGE to get all members
        and then GEOPOS to get their coordinates.
        """
        key = self._get_geo_key(plant_id, layer)
        # Get all members
        members = await self.redis.zrange(key, 0, -1)
        if not members:
            return []
            
        # Get coordinates for all members
        positions = await self.redis.geopos(key, *members)
        
        parsed = []
        for member, pos in zip(members, positions):
            if pos:
                parsed.append({
                    "entity_id": member.decode("utf-8") if isinstance(member, bytes) else member,
                    "longitude": float(pos[0]),
                    "latitude": float(pos[1])
                })
        return parsed
