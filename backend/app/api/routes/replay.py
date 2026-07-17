"""
Replay & Timeline APIs (Phase 7).
"""

from fastapi import APIRouter
from app.replay.timeline import TimelineService
from app.replay.engine import ReplayEngine

router = APIRouter()
timeline_service = TimelineService()
replay_engine = ReplayEngine()


@router.get("/timeline/entity/{entity_id}")
async def get_entity_timeline(entity_id: str) -> list[dict]:
    return timeline_service.get_entity_timeline(entity_id)


@router.get("/incident/{incident_id}")
async def replay_incident(incident_id: str) -> dict:
    return replay_engine.replay_incident(incident_id)
