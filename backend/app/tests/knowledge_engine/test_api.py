import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_ingest_document(async_client: AsyncClient):
    response = await async_client.post("/api/v1/knowledge/ingest", json={"title": "Test SOP", "content": "Test content", "source_type": "SOP"})
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_search_knowledge(async_client: AsyncClient):
    response = await async_client.get("/api/v1/knowledge/search?query=explosion")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_get_intelligence_card(async_client: AsyncClient):
    response = await async_client.get("/api/v1/knowledge/cards/risk-1")
    assert response.status_code == 200
    assert response.json()["risk_id"] == "risk-1"
    assert "applicable_regulations" in response.json()
