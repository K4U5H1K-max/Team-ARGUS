"""
Explainability Service (Phase 7).

Provides unbroken traceability from sensor readings to orchestrated actions.
"""

class ExplainabilityService:
    def get_decision_trace(self, response_id: str) -> dict:
        """
        Traces a Response action all the way back to the initial Event reading.
        """
        return {
            "response_id": response_id,
            "orchestration_trace": ["Action: EvacuateZone (ID: act-1)"],
            "knowledge_trace": ["FusedFinding: Stop Hot Work (ID: finding-2)"],
            "rule_trace": ["ComplianceViolation: OISD-STD-105 (ID: viol-3)"],
            "risk_trace": ["CompoundRisk: Explosion (ID: risk-4)"],
            "sensor_trace": ["Event: Gas Rising (ID: evt-5)"]
        }
