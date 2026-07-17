import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_all_risks(async_client: AsyncClient):
    response = await async_client.get("/api/v1/risks/")
    assert response.status_code == 200
    assert response.json() == []

@pytest.mark.asyncio
async def test_get_risk_by_id(async_client: AsyncClient):
    response = await async_client.get("/api/v1/risks/risk-1")
    assert response.status_code == 200
    assert response.json()["risk_id"] == "risk-1"

@pytest.mark.asyncio
async def test_get_risk_explanation(async_client: AsyncClient):
    response = await async_client.get("/api/v1/risks/explanations/risk-1")
    assert response.status_code == 200
    assert "reasoning_trace" in response.json()
