"""
Deterministic Workflow Templates (Phase 6).

Predefined DAGs for critical industrial hazards.
"""

from app.response_engine.models.actions import (
    BaseAction,
    EvacuateZoneAction,
    SuspendPermitAction,
    TriggerAlarmAction,
    NotifySafetyOfficerAction,
    NotifyEmergencyTeamAction,
    CaptureEvidenceAction,
    GenerateIncidentReportAction
)
from app.response_engine.models.state import ApprovalMode

def build_explosion_workflow(zone_id: str | None = None) -> list[BaseAction]:
    """
    DAG for Explosion Risk:
    1. Suspend Permits & Trigger Alarm & Capture Evidence (Parallel)
    2. Evacuate Zone (Depends on Alarm, MANUAL approval)
    3. Notify Teams (Parallel)
    4. Generate Report (Depends on everything)
    """
    actions = []
    
    # Tier 1 (No dependencies)
    suspend = SuspendPermitAction(payload={"zone_id": zone_id})
    alarm = TriggerAlarmAction(payload={"zone_id": zone_id, "level": "CRITICAL"})
    evidence = CaptureEvidenceAction()
    actions.extend([suspend, alarm, evidence])
    
    # Tier 2
    evacuate = EvacuateZoneAction(
        payload={"zone_id": zone_id},
        dependencies=[alarm.action_id],
        approval_mode=ApprovalMode.MANUAL # Human must confirm evacuation
    )
    notify_safety = NotifySafetyOfficerAction(
        dependencies=[alarm.action_id]
    )
    notify_fire = NotifyEmergencyTeamAction(
        payload={"team": "FIRE_RESCUE"},
        dependencies=[alarm.action_id]
    )
    actions.extend([evacuate, notify_safety, notify_fire])
    
    # Tier 3 (Final step)
    report = GenerateIncidentReportAction(
        dependencies=[
            suspend.action_id, 
            evidence.action_id, 
            evacuate.action_id, 
            notify_safety.action_id, 
            notify_fire.action_id
        ]
    )
    actions.append(report)
    
    return actions
