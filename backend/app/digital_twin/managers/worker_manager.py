"""
Worker Manager.
"""

from app.digital_twin.entities.worker import Worker, WorkerStatus
from app.digital_twin.managers.base import BaseManager
from app.digital_twin.store.base import DigitalTwinStore


class WorkerManager(BaseManager[Worker]):
    """Manager for Worker entities."""

    def __init__(self, store: DigitalTwinStore) -> None:
        super().__init__(store, Worker)

    async def handle_location_update(
        self, worker_id: str, plant_id: str, zone_id: str, name: str | None = None
    ) -> Worker:
        """Update a worker's physical location."""
        worker = await self.get_or_create(
            worker_id, name=name or f"Worker-{worker_id}"
        )
        worker.update_location(plant_id, zone_id)
        await self.save(worker)
        return worker

    async def handle_status_update(
        self, worker_id: str, status: WorkerStatus, name: str | None = None
    ) -> Worker:
        """Update a worker's shift or safety status."""
        worker = await self.get_or_create(
            worker_id, name=name or f"Worker-{worker_id}"
        )
        worker.update_status(status)
        await self.save(worker)
        return worker
