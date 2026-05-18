"""Test configuration and fixtures."""
import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session():
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
def sample_property_data():
    return {
        "external_id": "test-001",
        "source": "test",
        "title": "Test Apartment Mokotów",
        "description": "Nice 2-room apartment in central location",
        "property_type": "apartment",
        "price": 650000.0,
        "area": 55.0,
        "rooms": 2,
        "floor": 3,
        "total_floors": 8,
        "city": "Warszawa",
        "district": "Mokotów",
        "latitude": 52.19,
        "longitude": 21.01,
        "year_built": 2015,
        "image_urls": ["https://example.com/img1.jpg", "https://example.com/img2.jpg"],
        "url": "https://test.example.com/listing/test-001",
    }
