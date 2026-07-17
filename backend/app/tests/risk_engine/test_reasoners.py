import pytest
import pytest_asyncio
from redis.asyncio import Redis

from app.core.config import settings
from app.digital_twin.snapshots.changeset import DigitalTwinChangeSet
from app.risk_engine.evidence.graph import ReasoningGraph
from app.risk_engine.reasoning.standard import WorkerReasoner, PermitReasoner
from app.risk_engine.reasoning.temporal import TemporalReasoner


@pytest.fixture
def mock_graph():
    cs = DigitalTwinChangeSet(changeset_id="cs-1", correlation_id="c-1", plant_id="plant-1")
    cs.add_change(entity_id="worker-1", entity_type="Worker", version=1, payload={"zone_id": "zone-1"})
    cs.add_change(entity_id="permit-1", entity_type="Permit", version=1, payload={"status": "active", "permit_type": "Hot Work"})
    return ReasoningGraph(changeset=cs)


@pytest.mark.asyncio
async def test_worker_reasoner(mock_graph):
    reasoner = WorkerReasoner()
    await reasoner.process(mock_graph)
    
    assert len(mock_graph.evidence) == 1
    assert mock_graph.evidence[0].source == "worker_location"


@pytest.mark.asyncio
async def test_permit_reasoner(mock_graph):
    reasoner = PermitReasoner()
    await reasoner.process(mock_graph)
    
    assert len(mock_graph.evidence) == 1
    assert mock_graph.evidence[0].source == "ptw_system"


@pytest_asyncio.fixture
async def redis():
    r = Redis.from_url(settings.redis_url)
    yield r
    # Cleanup temporal keys
    keys = await r.keys("temporal:*")
    if keys:
        await r.delete(*keys)
    await r.aclose()


@pytest.mark.asyncio
async def test_temporal_reasoner(redis):
    cs = DigitalTwinChangeSet(changeset_id="cs-2", correlation_id="c-2", plant_id="plant-1")
    cs.add_change(entity_id="sensor-1", entity_type="Sensor", version=1, payload={"sensor_type": "gas", "current_value": 5.0})
    
    graph1 = ReasoningGraph(changeset=cs)
    reasoner = TemporalReasoner(redis)
    await reasoner.process(graph1)
    
    # Needs two points for a trend
    assert len(graph1.temporal_relationships) == 0
    
    # Second reading
    cs2 = DigitalTwinChangeSet(changeset_id="cs-3", correlation_id="c-3", plant_id="plant-1")
    cs2.add_change(entity_id="sensor-1", entity_type="Sensor", version=2, payload={"sensor_type": "gas", "current_value": 20.0})
    
    graph2 = ReasoningGraph(changeset=cs2)
    await reasoner.process(graph2)
    
    assert len(graph2.temporal_relationships) == 1
    trend = graph2.temporal_relationships[0]
    assert trend.trend == "RISING"
    assert trend.rate_of_change == 15.0
