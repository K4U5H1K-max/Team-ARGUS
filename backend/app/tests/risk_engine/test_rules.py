import pytest

from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.risk_engine.evidence.graph import ReasoningGraph, Evidence, TemporalTrend, KnowledgeRelationship
from app.risk_engine.rules.base import ExplosionRiskRule, ConfinedSpaceRiskRule


def test_explosion_risk_rule():
    cs = DigitalTwinChangeSet(changeset_id="1", correlation_id="1", plant_id="1")
    graph = ReasoningGraph(changeset=cs)
    
    # Needs Gas Rising + Hot Work Active
    graph.add_temporal(TemporalTrend(entity_id="gas-1", metric="gas", trend="RISING", rate_of_change=10.0))
    graph.add_evidence(Evidence(source="ptw_system", timestamp="123", confidence=1.0, data={"permit_type": "hot work", "status": "active"}))
    
    rule = ExplosionRiskRule()
    assert rule.evaluate(graph) is True
    
    # Test NOT triggered if permit is inactive
    graph2 = ReasoningGraph(changeset=cs)
    graph2.add_temporal(TemporalTrend(entity_id="gas-1", metric="gas", trend="RISING", rate_of_change=10.0))
    graph2.add_evidence(Evidence(source="ptw_system", timestamp="123", confidence=1.0, data={"permit_type": "hot work", "status": "closed"}))
    
    assert rule.evaluate(graph2) is False


def test_confined_space_risk_rule():
    cs = DigitalTwinChangeSet(changeset_id="1", correlation_id="1", plant_id="1")
    graph = ReasoningGraph(changeset=cs)
    
    # Needs Low O2 + Confined Space Zone + No Permit
    graph.add_evidence(Evidence(source="iot", timestamp="123", confidence=1.0, data={"sensor_type": "oxygen", "current_value": 18.0}))
    graph.add_knowledge(KnowledgeRelationship(subject_id="worker-1", relation="LOCATED_IN", target_id="zone-confined-1"))
    
    rule = ConfinedSpaceRiskRule()
    assert rule.evaluate(graph) is True
    
    # If permit added, it should NOT trigger
    graph.add_evidence(Evidence(source="ptw_system", timestamp="123", confidence=1.0, data={"status": "active"}))
    assert rule.evaluate(graph) is False
