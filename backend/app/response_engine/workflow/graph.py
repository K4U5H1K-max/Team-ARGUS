"""
LangGraph Orchestrator for the Response Engine (Phase 6).
"""

from typing import Any
import structlog
from langgraph.graph import StateGraph, START, END

from app.response_engine.workflow.state import ResponseState
from app.response_engine.planner.builder import ResponsePlanner
from app.response_engine.executor.dispatcher import ActionDispatcher
from app.response_engine.reports.generator import ReportGenerator
from app.response_engine.models.state import ExecutionState, ApprovalMode

logger = structlog.get_logger(__name__)


# ---------------------------------------------------------------------------
# Workflow Nodes
# ---------------------------------------------------------------------------

async def response_planner_node(state: ResponseState) -> dict[str, Any]:
    """Builds the ResponsePlan from the IntelligenceCard."""
    planner = ResponsePlanner()
    plan = planner.build_plan(state["card"])
    
    # Capture Evidence BEFORE executing anything
    generator = ReportGenerator()
    plan.evidence_bundle = generator.capture_evidence(plan)
    
    return {"plan": plan, "status": "planned"}


async def dependency_resolver_node(state: ResponseState) -> dict[str, Any]:
    """Finds actions that are ready to run (dependencies met)."""
    plan = state["plan"]
    ready_to_run = False
    
    completed_ids = {a.action_id for a in plan.actions if a.state == ExecutionState.COMPLETED}
    
    for action in plan.actions:
        if action.state in [ExecutionState.PLANNED, ExecutionState.READY, ExecutionState.WAITING_APPROVAL]:
            # Check dependencies
            deps_met = all(dep in completed_ids for dep in action.dependencies)
            if deps_met:
                if action.state == ExecutionState.PLANNED:
                    action.state = ExecutionState.READY
                ready_to_run = True
                
    return {"status": "resolved", "plan": plan}


async def approval_checker_node(state: ResponseState) -> dict[str, Any]:
    """Checks if any READY action requires MANUAL approval."""
    plan = state["plan"]
    requires_approval = False
    
    for action in plan.actions:
        if action.state == ExecutionState.READY:
            if action.approval_mode == ApprovalMode.MANUAL:
                action.state = ExecutionState.WAITING_APPROVAL
                requires_approval = True
                logger.info("manual_approval_required", action_id=action.action_id)
                
    return {"status": "checked_approvals", "requires_manual_approval": requires_approval, "plan": plan}


async def execution_scheduler_node(state: ResponseState) -> dict[str, Any]:
    """Dispatches all READY actions in parallel."""
    plan = state["plan"]
    dispatcher = ActionDispatcher()
    
    for action in plan.actions:
        if action.state == ExecutionState.READY:
            await dispatcher.dispatch(action) # This will set to COMPLETED for now
            
    return {"status": "dispatched", "plan": plan}


async def completion_validator_node(state: ResponseState) -> dict[str, Any]:
    """Checks if all actions are completed, or if we need to loop back."""
    plan = state["plan"]
    all_done = all(a.state == ExecutionState.COMPLETED for a in plan.actions)
    
    if all_done:
        generator = ReportGenerator()
        report = generator.generate_report(plan)
        return {"status": "completed", "all_actions_completed": True, "report": report}
    else:
        return {"status": "validating", "all_actions_completed": False}


# ---------------------------------------------------------------------------
# Edges and Routing
# ---------------------------------------------------------------------------

def check_loop_condition(state: ResponseState) -> str:
    """Decides whether to loop back and resolve dependencies, wait, or finish."""
    if state["all_actions_completed"]:
        return "end"
    if state["requires_manual_approval"]:
        # In a real async system, this suspends the graph until an API wakes it up.
        # For the demo, we will automatically "approve" it to allow it to finish.
        for a in state["plan"].actions:
            if a.state == ExecutionState.WAITING_APPROVAL:
                a.state = ExecutionState.READY
        return "scheduler"
    return "resolver"


# ---------------------------------------------------------------------------
# Graph Construction
# ---------------------------------------------------------------------------

def create_response_workflow() -> StateGraph:
    """Builds the deterministic orchestration state machine."""
    workflow = StateGraph(ResponseState)
    
    workflow.add_node("planner", response_planner_node)
    workflow.add_node("resolver", dependency_resolver_node)
    workflow.add_node("checker", approval_checker_node)
    workflow.add_node("scheduler", execution_scheduler_node)
    workflow.add_node("validator", completion_validator_node)
    
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "resolver")
    workflow.add_edge("resolver", "checker")
    workflow.add_edge("checker", "scheduler")
    workflow.add_edge("scheduler", "validator")
    
    # Conditional edge to loop through DAG
    workflow.add_conditional_edges(
        "validator",
        check_loop_condition,
        {
            "end": END,
            "scheduler": "scheduler",
            "resolver": "resolver"
        }
    )
    
    return workflow.compile()


response_graph = create_response_workflow()
