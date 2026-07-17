"""
LangGraph State Definition for Risk Engine.
"""

from typing import Any, TypedDict
from app.risk_engine.evidence.graph import ReasoningGraph


class RiskState(TypedDict):
    """
    The state passed through the Risk Engine LangGraph workflow.
    Since ReasoningGraph is mutated directly by nodes (passed by reference),
    we mostly just track the status and the graph itself.
    """
    reasoning_graph: ReasoningGraph
    status: str
