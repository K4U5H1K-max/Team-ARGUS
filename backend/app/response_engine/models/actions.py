"""
Action Models (Phase 6).

Represents individual deterministic response actions within a DAG.
"""

from typing import Any
import uuid
import datetime
from pydantic import BaseModel, Field

from app.response_engine.models.state import ExecutionState, ApprovalMode


class BaseAction(BaseModel):
    """Base class for all orchestration actions."""
    action_id: str = Field(default_factory=lambda: f"act-{uuid.uuid4()}")
    action_type: str
    
    state: ExecutionState = ExecutionState.PLANNED
    approval_mode: ApprovalMode = ApprovalMode.AUTO
    
    dependencies: list[str] = Field(default_factory=list) # List of action_ids that must complete first
    
    priority: int = 1
    retry_policy: int = 3
    
    timestamp: str | None = None
    duration_ms: int = 0
    
    result: dict[str, Any] | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class EvacuateZoneAction(BaseAction):
    action_type: str = "EvacuateZone"

class SuspendPermitAction(BaseAction):
    action_type: str = "SuspendPermit"

class ShutdownMachineAction(BaseAction):
    action_type: str = "ShutdownMachine"

class TriggerAlarmAction(BaseAction):
    action_type: str = "TriggerAlarm"

class NotifySafetyOfficerAction(BaseAction):
    action_type: str = "NotifySafetyOfficer"

class NotifyEmergencyTeamAction(BaseAction):
    action_type: str = "NotifyEmergencyTeam"

class CaptureEvidenceAction(BaseAction):
    action_type: str = "CaptureEvidence"

class LockHazardZoneAction(BaseAction):
    action_type: str = "LockHazardZone"

class CreateIncidentAction(BaseAction):
    action_type: str = "CreateIncident"

class GenerateIncidentReportAction(BaseAction):
    action_type: str = "GenerateIncidentReport"
