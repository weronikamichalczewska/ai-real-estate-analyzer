"""Tests for analytics endpoints."""
import pytest


@pytest.mark.asyncio
async def test_overview_empty_db(client):
    response = await client.get("/api/analytics/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_listings" in data
    assert "avg_price_per_sqm" in data
    assert "anomalies_detected" in data


@pytest.mark.asyncio
async def test_city_breakdown(client, sample_property_data, db_session):
    from app.services.property_service import PropertyService
    from app.schemas.property import PropertyCreate

    svc = PropertyService(db_session)
    await svc.create(PropertyCreate(**{**sample_property_data, "external_id": "analytics-001"}))
    await db_session.commit()

    response = await client.get("/api/analytics/cities")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_price_distribution(client, sample_property_data, db_session):
    from app.services.property_service import PropertyService
    from app.schemas.property import PropertyCreate

    svc = PropertyService(db_session)
    for i in range(3):
        d = {**sample_property_data, "external_id": f"dist-test-{i}", "price": 400000 + i * 100000}
        await svc.create(PropertyCreate(**d))
    await db_session.commit()

    response = await client.get("/api/analytics/price-distribution?buckets=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    for bucket in data:
        assert "bucket_start" in bucket
        assert "bucket_end" in bucket
        assert "count" in bucket


@pytest.mark.asyncio
async def test_heatmap_data(client):
    response = await client.get("/api/analytics/heatmap")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_top_investments_empty(client):
    response = await client.get("/api/analytics/top-investments")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
