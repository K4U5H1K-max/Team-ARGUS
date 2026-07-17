"""
Zone Manager.
"""

from app.digital_twin.entities.zone import RiskLevel, Zone
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class ZoneManager(BaseManager[Zone]):
    """Manager for Zone entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Zone)

    async def handle_risk_update(
        self, zone_id: str, plant_id: str, risk_level: RiskLevel, name: str | None = None
    ) -> Zone:
        """Update the computed risk level of a zone."""
        zone = await self.get_or_create(
            zone_id, plant_id=plant_id, name=name or f"Zone-{zone_id}"
        )
        zone.update_risk_level(risk_level)
        await self.save(zone)
        return zone
