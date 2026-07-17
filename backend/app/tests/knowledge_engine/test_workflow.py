import pytest

from app.services.risk_bus import RiskEvent
from app.knowledge_engine.workflow.graph import knowledge_graph


@pytest.mark.asyncio
async def test_advanced_knowledge_workflow():
    # Simulate a RiskEvent triggering the pipeline
    event = RiskEvent(
        event_type="RiskDetected",
        risk_id="risk-123",
        severity="CRITICAL",
        probability=0.9,
        data={
            "description": "High explosion risk: Rising gas levels detected near active hot work permit."
        }
    )

    initial_state = {
        "risk_event": event,
        "search_queries": [],
        "search_filters": {},
        "retrieved_documents": [],
        "extracted_knowledge": [],
        "fused_findings": [],
        "status": "init"
    }

    # Execute deterministic pipeline
    final_state = await knowledge_graph.ainvoke(initial_state)

    # Check status
    assert final_state["status"] == "card_built"
    
    # Check that the Safety Intelligence Card was produced
    card = final_state.get("intelligence_card")
    assert card is not None
    assert card.risk_id == "risk-123"
    
    # Check Deterministic Compliance Engine
    assert len(card.compliance_report) > 0
    violation = card.compliance_report[0]
    assert violation.regulation_id == "reg-oisd-105"
    
    # Check Fusion Engine: Stop Hot Work should be fused from OISD and SOP
    stop_hw = [r for r in card.recommended_actions if "stop hot work" in r.description.lower()]
    assert len(stop_hw) == 1
    # Should have 2 supporting documents (OISD and SOP)
    assert len(stop_hw[0].supporting_document_ids) == 2
    
    # Check distinction between Preventive (structural) and Recommended (operational)
    assert len(card.preventive_measures) > 0
    assert len(card.recommended_actions) > 0
    
    # Check Weighted Historical Similarity
    assert len(card.historical_similarity) == 1
    sim = card.historical_similarity[0]
    assert sim.spatial_similarity == 0.92
    assert sim.equipment_similarity == 0.96
    assert sim.overall_similarity > 0.90
    
    # Check Multi-Collection Stats
    stats = card.multi_collection_statistics
    assert stats["Historical Incidents"] == 1
    assert stats["OISD Clauses"] == 1
    assert stats["SOPs"] == 1
