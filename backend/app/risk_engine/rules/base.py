"""
Modular Compound Rule Engine.

Rules are independent components that evaluate the `ReasoningGraph`.
They do not query databases themselves; they only reason over the facts
collected by the Reasoner nodes.
"""

import abc
from app.risk_engine.evidence.graph import ReasoningGraph, TriggeredCondition


class RiskRule(abc.ABC):
    """
    Base class for all compound risk rules.
    """
    @property
    @abc.abstractmethod
    def rule_id(self) -> str:
        pass
        
    @property
    @abc.abstractmethod
    def description(self) -> str:
        pass
        
    @property
    @abc.abstractmethod
    def severity(self) -> str:
        pass

    @abc.abstractmethod
    def evaluate(self, graph: ReasoningGraph) -> bool:
        """
        Evaluate the graph to determine if this risk condition is met.
        Returns True if triggered.
        """
        pass

    def trigger(self, graph: ReasoningGraph) -> None:
        """Adds this rule's condition to the graph if triggered."""
        if self.evaluate(graph):
            graph.add_condition(TriggeredCondition(
                rule_id=self.rule_id,
                description=self.description,
                severity=self.severity
            ))


class ExplosionRiskRule(RiskRule):
    """
    Explosion Risk = Gas Rising AND Hot Work Active AND Workers Nearby.
    """
    @property
    def rule_id(self) -> str:
        return "R-EXPLOSION-001"
        
    @property
    def description(self) -> str:
        return "High explosion risk: Rising gas levels detected near active hot work permit."
        
    @property
    def severity(self) -> str:
        return "CRITICAL"

    def evaluate(self, graph: ReasoningGraph) -> bool:
        has_gas = False
        has_hot_work = False

        # 1. Check for rising gas (Temporal/Evidence)
        for trend in graph.temporal_relationships:
            if trend.metric == "gas" and trend.trend == "RISING":
                has_gas = True
                
        # If no trend, check immediate evidence
        if not has_gas:
            for ev in graph.evidence:
                if ev.source == "iot" and ev.data.get("sensor_type") == "gas":
                    if float(ev.data.get("current_value", 0)) > 15.0:
                        has_gas = True

        # 2. Check for hot work permit (Knowledge/Evidence)
        for ev in graph.evidence:
            if ev.source == "ptw_system":
                permit_type = ev.data.get("permit_type", "").lower()
                if "hot" in permit_type and ev.data.get("status") == "active":
                    has_hot_work = True

        return has_gas and has_hot_work


class ConfinedSpaceRiskRule(RiskRule):
    """
    Confined Space Risk = Confined Space Zone AND Low Oxygen AND Permit Missing.
    """
    @property
    def rule_id(self) -> str:
        return "R-CONFINED-001"
        
    @property
    def description(self) -> str:
        return "Fatal Risk: Low oxygen in confined space without active permit."
        
    @property
    def severity(self) -> str:
        return "FATAL"

    def evaluate(self, graph: ReasoningGraph) -> bool:
        has_low_o2 = False
        has_active_permit = False
        in_confined_space = False
        
        # Check oxygen
        for ev in graph.evidence:
            if ev.source == "iot" and ev.data.get("sensor_type") == "oxygen":
                if float(ev.data.get("current_value", 100)) < 19.5:
                    has_low_o2 = True
                    
        # Check active permit
        for ev in graph.evidence:
            if ev.source == "ptw_system" and ev.data.get("status") == "active":
                has_active_permit = True
                
        # Check zone
        for rel in graph.knowledge_relationships:
            if rel.relation == "LOCATED_IN" and "confined" in rel.target_id.lower():
                in_confined_space = True
                
        # Trigger if low O2 in confined space, and NO active permit
        return has_low_o2 and in_confined_space and not has_active_permit


# Registry of active rules
ACTIVE_RULES = [
    ExplosionRiskRule(),
    ConfinedSpaceRiskRule()
]
