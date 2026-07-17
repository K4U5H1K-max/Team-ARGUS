import pytest

from app.knowledge_engine.workflow.state import SafetyIntelligenceCard
from app.response_engine.models.state import ExecutionState, ApprovalMode
from app.response_engine.workflow.graph import response_graph

@pytest.mark.asyncio
async def test_response_workflow():
    # Setup the mock card
    card = SafetyIntelligenceCard(
        risk_id="risk-1",
        risk_summary="Explosion risk",
        confidence=0.9
    )
    
    initial_state = {
        "card": card,
        "plan": None,
        "status": "init",
        "all_actions_completed": False,
        "requires_manual_approval": False,
        "report": None
    }
    
    # Run the DAG
    final_state = await response_graph.ainvoke(initial_state)
    
    # Check completion
    assert final_state["status"] == "completed"
    assert final_state["all_actions_completed"] is True
    
    plan = final_state["plan"]
    assert plan is not None
    assert plan.evidence_bundle is not None
    
    # Check that manual approval was correctly forced (in reality, it pauses)
    # The graph test auto-approves via check_loop_condition for demonstration
    evacuate_actions = [a for a in plan.actions if a.action_type == "EvacuateZone"]
    assert len(evacuate_actions) == 1
    assert evacuate_actions[0].approval_mode == ApprovalMode.MANUAL
    
    # Check that all actions completed
    assert all(a.state == ExecutionState.COMPLETED for a in plan.actions)
    
    # Check incident report
    report = final_state["report"]
    assert report is not None
    assert len(report.actions_executed) == len(plan.actions)
    assert len(report.people_notified) == 2 # Safety Officer and Fire Team
