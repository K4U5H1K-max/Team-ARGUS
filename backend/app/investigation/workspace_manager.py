"""
Investigation Workspace Manager (Phase 8).

Manages state for active incident investigations, allowing operators
to save annotations, bookmarks, and root cause analyses to a persistent folder.
"""

from typing import Any
import structlog
from datetime import datetime, timezone

logger = structlog.get_logger(__name__)

class InvestigationWorkspaceManager:
    def __init__(self):
        # In production, this saves to the Postgres `investigations` table
        self._workspaces: dict[str, dict[str, Any]] = {}

    def open_workspace(self, incident_id: str, user_id: str) -> dict[str, Any]:
        """Creates or retrieves an active investigation workspace."""
        if incident_id not in self._workspaces:
            self._workspaces[incident_id] = {
                "incident_id": incident_id,
                "investigator": user_id,
                "status": "OPEN",
                "annotations": [],
                "bookmarks": [],
                "root_cause_summary": None,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            logger.info("investigation_workspace_opened", incident_id=incident_id)
        return self._workspaces[incident_id]

    def add_annotation(self, incident_id: str, timeline_id: str, note: str) -> None:
        """Adds a human note to a specific AI timeline event."""
        if incident_id in self._workspaces:
            self._workspaces[incident_id]["annotations"].append({
                "timeline_id": timeline_id,
                "note": note,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
