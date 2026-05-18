"""Tests for property API endpoints."""
import pytest


@pytest.mark.asyncio
async def test_list_properties_empty(client):
    response = await client.get("/api/properties")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 0
    assert data["page"] == 1


@pytest.mark.asyncio
async def test_create_and_get_property(client, sample_property_data, db_session):
    from app.services.property_service import PropertyService
    from app.schemas.property import PropertyCreate

    svc = PropertyService(db_session)
    prop = await svc.create(PropertyCreate(**sample_property_data))
    await db_session.commit()

    response = await client.get(f"/api/properties/{prop.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == sample_property_data["title"]
    assert data["city"] == "Warszawa"
    assert data["price"] == 650000.0


@pytest.mark.asyncio
async def test_get_nonexistent_property(client):
    import uuid
    fake_id = uuid.uuid4()
    response = await client.get(f"/api/properties/{fake_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_filter_by_city(client, sample_property_data, db_session):
    from app.services.property_service import PropertyService
    from app.schemas.property import PropertyCreate

    svc = PropertyService(db_session)
    await svc.create(PropertyCreate(**{**sample_property_data, "external_id": "filter-test-001"}))
    await db_session.commit()

    response = await client.get("/api/properties?city=Warszawa")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert "Warszawa" in (item["city"] or "")


@pytest.mark.asyncio
async def test_filter_by_price_range(client, sample_property_data, db_session):
    from app.services.property_service import PropertyService
    from app.schemas.property import PropertyCreate

    svc = PropertyService(db_session)
    await svc.create(PropertyCreate(**{**sample_property_data, "external_id": "price-test-001"}))
    await db_session.commit()

    response = await client.get("/api/properties?min_price=500000&max_price=800000")
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert 500000 <= item["price"] <= 800000


@pytest.mark.asyncio
async def test_pagination(client):
    response = await client.get("/api/properties?page=1&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["items"]) <= 5


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
