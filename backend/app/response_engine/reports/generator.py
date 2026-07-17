"""
Incident Report Generator (Phase 6).
"""

from app.response_engine.models.plan import ResponsePlan, IncidentReport, EvidenceBundle

class ReportGenerator:
    def capture_evidence(self, plan: ResponsePlan) -> EvidenceBundle:
        """
        Creates an immutable bundle of the exact system state prior to execution.
        """
        bundle = EvidenceBundle()
        # In a real system, query the Digital Twin, Redis stores, etc.
        bundle.digital_twin_snapshot = {"status": "captured"}
        return bundle

    def generate_report(self, plan: ResponsePlan) -> IncidentReport:
        """
        Generates the final LLM-free JSON IncidentReport.
        """
        report = IncidentReport(
            plan_id=plan.plan_id,
            supporting_evidence_bundle_id=plan.evidence_bundle.bundle_id if plan.evidence_bundle else "missing"
        )
        
        for action in plan.actions:
            report.actions_executed.append(action)
            if action.action_type in ["NotifySafetyOfficer", "NotifyEmergencyTeam"]:
                report.people_notified.append(action.action_type)
                
        return report
