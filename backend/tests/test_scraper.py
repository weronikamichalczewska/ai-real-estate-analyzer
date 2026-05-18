"""Tests for scraper utilities and parsers."""
import pytest
from app.utils.dedup import compute_content_hash, is_fuzzy_duplicate
from app.scraper.user_agents import get_random_user_agent, get_random_headers


def test_content_hash_same_inputs():
    h1 = compute_content_hash("Test Apartment", 500000, 55.0, "Warszawa")
    h2 = compute_content_hash("Test Apartment", 500000, 55.0, "Warszawa")
    assert h1 == h2


def test_content_hash_different_inputs():
    h1 = compute_content_hash("Test Apartment", 500000, 55.0, "Warszawa")
    h2 = compute_content_hash("Other Property", 900000, 90.0, "Kraków")
    assert h1 != h2


def test_content_hash_price_rounding():
    # Small price differences should hash the same
    h1 = compute_content_hash("Test", 500999, 55.0, "Warszawa")
    h2 = compute_content_hash("Test", 500001, 55.0, "Warszawa")
    assert h1 == h2


def test_fuzzy_duplicate_identical():
    result = is_fuzzy_duplicate(
        "Mieszkanie 3 pokoje Mokotów", "Mieszkanie 3 pokoje Mokotów",
        500000, 500000, 55.0, 55.0,
    )
    assert result is True


def test_fuzzy_duplicate_slight_variation():
    result = is_fuzzy_duplicate(
        "Mieszkanie 3 pokoje Mokotów Warszawa",
        "Mieszkanie 3 pokoje Mokotów, Warszawa",
        500000, 498000, 55.0, 55.5,
    )
    assert result is True


def test_fuzzy_duplicate_different():
    result = is_fuzzy_duplicate(
        "Mieszkanie 3 pokoje Mokotów",
        "Dom jednorodzinny Ursynów ogród",
        500000, 1800000, 55.0, 180.0,
    )
    assert result is False


def test_fuzzy_duplicate_price_too_different():
    result = is_fuzzy_duplicate(
        "Mieszkanie 3 pokoje Mokotów",
        "Mieszkanie 3 pokoje Mokotów",
        500000, 800000, 55.0, 55.0,
        price_tolerance_pct=0.05,
    )
    assert result is False


def test_user_agent_returns_string():
    ua = get_random_user_agent()
    assert isinstance(ua, str)
    assert len(ua) > 20


def test_random_headers_structure():
    headers = get_random_headers()
    assert "User-Agent" in headers
    assert "Accept" in headers
    assert "Accept-Language" in headers


@pytest.mark.asyncio
async def test_otodom_scraper_demo_mode():
    from app.scraper.otodom import OtodomScraper
    results = []
    async with OtodomScraper(demo_mode=True) as scraper:
        async for prop in scraper.scrape(cities=["warszawa"]):
            results.append(prop)
    assert len(results) > 0
    assert all(p.source == "otodom" for p in results)
    assert all(p.title for p in results)


@pytest.mark.asyncio
async def test_olx_scraper_demo_mode():
    from app.scraper.olx import OlxScraper
    results = []
    async with OlxScraper(demo_mode=True) as scraper:
        async for prop in scraper.scrape(cities=["warszawa"]):
            results.append(prop)
    assert len(results) > 0
    assert all(p.source == "olx" for p in results)
