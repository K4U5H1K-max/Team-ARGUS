"""
Knowledge Graph Models and Constants (Phase 7).

Defines the exact Node labels and Relationship types for the Neo4j schema.
"""

from enum import Enum

class NodeLabel(str, Enum):
    PLANT = "Plant"
    ZONE = "Zone"
    WORKER = "Worker"
    MACHINE = "Machine"
    SENSOR = "Sensor"
    PERMIT = "Permit"
    MAINTENANCE = "Maintenance"
    HAZARD = "Hazard"
    INCIDENT = "Incident"
    RISK = "Risk"
    RECOMMENDATION = "Recommendation"
    SAFETY_CARD = "SafetyIntelligenceCard"
    DOCUMENT = "Document"
    CLAUSE = "Clause"
    SOP = "SOP"
    ROOT_CAUSE = "RootCause"
    EVIDENCE = "Evidence"
    FINDING = "Finding"
    ACTION = "Action"
    RESPONSE_PLAN = "ResponsePlan"
    INCIDENT_REPORT = "IncidentReport"


class EdgeType(str, Enum):
    WORKS_IN = "WORKS_IN"
    LOCATED_IN = "LOCATED_IN"
    ASSIGNED_TO = "ASSIGNED_TO"
    MONITORS = "MONITORS"
    CONNECTED_TO = "CONNECTED_TO"
    PART_OF = "PART_OF"
    GENERATED = "GENERATED"
    DETECTED = "DETECTED"
    TRIGGERED = "TRIGGERED"
    RELATED_TO = "RELATED_TO"
    VIOLATED = "VIOLATED"
    REFERENCES = "REFERENCES"
    SUPPORTED_BY = "SUPPORTED_BY"
    EXECUTED = "EXECUTED"
    AFFECTED = "AFFECTED"
    OBSERVED = "OBSERVED"
    RECOMMENDED = "RECOMMENDED"
    RESPONDED_TO = "RESPONDED_TO"
    DERIVED_FROM = "DERIVED_FROM"
    HAS_TIMELINE = "HAS_TIMELINE"
