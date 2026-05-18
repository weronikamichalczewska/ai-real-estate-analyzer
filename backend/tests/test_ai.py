"""Tests for AI service functions."""
import pytest
from app.services.ai_service import (
    calculate_investment_score,
    detect_price_anomaly,
    calculate_scam_score,
    generate_ai_summary,
)


def test_investment_score_high_value():
    """Property priced below market with good attributes should score high."""
    score = calculate_investment_score(
        price=500000, area=60, rooms=3,
        city="Warszawa", district="Mokotów",
        year_built=2020, floor=3, total_floors=8,
        market_avg_price_per_sqm=15000, image_count=8,
    )
    assert score >= 60


def test_investment_score_overpriced():
    """Property priced far above market should score low."""
    score = calculate_investment_score(
        price=2000000, area=40, rooms=1,
        city="Łódź", district="Unknown",
        year_built=1960, floor=0, total_floors=4,
        market_avg_price_per_sqm=7000, image_count=0,
    )
    assert score <= 30


def test_investment_score_no_images_penalty():
    score_with = calculate_investment_score(
        price=650000, area=55, rooms=2, city="Kraków", district="Stare Miasto",
        year_built=2018, floor=2, total_floors=5,
        market_avg_price_per_sqm=12000, image_count=10,
    )
    score_without = calculate_investment_score(
        price=650000, area=55, rooms=2, city="Kraków", district="Stare Miasto",
        year_built=2018, floor=2, total_floors=5,
        market_avg_price_per_sqm=12000, image_count=0,
    )
    assert score_with > score_without


def test_investment_score_bounds():
    for price in [100000, 500000, 5000000]:
        score = calculate_investment_score(
            price=price, area=50, rooms=2, city="Gdańsk", district="Centrum",
            year_built=2000, floor=2, total_floors=6,
            market_avg_price_per_sqm=11000, image_count=5,
        )
        assert 0 <= score <= 100


def test_anomaly_detection_below():
    is_anomaly, z_score = detect_price_anomaly(5000, city_avg=12000, city_std=2000)
    assert is_anomaly is True
    assert z_score < -2.0


def test_anomaly_detection_normal():
    is_anomaly, z_score = detect_price_anomaly(12000, city_avg=12000, city_std=2000)
    assert is_anomaly is False
    assert abs(z_score) < 0.1


def test_anomaly_detection_zero_std():
    is_anomaly, z_score = detect_price_anomaly(10000, city_avg=10000, city_std=0)
    assert is_anomaly is False
    assert z_score == 0.0


def test_scam_score_obvious_scam():
    score = calculate_scam_score(
        title="PILNIE SPRZEDAM!!! SUPER CENA!!!",
        description="Wyjeżdżam za granicę, tylko wiadomość prywatna, nie dzwonić",
        price=100000, area=60, city="Warszawa",
        image_count=0, market_avg_price_per_sqm=15000,
    )
    assert score >= 0.7


def test_scam_score_legit_listing():
    score = calculate_scam_score(
        title="Mieszkanie 3 pokoje Mokotów",
        description="Ładne, zadbane mieszkanie z balkonem. Polecam!",
        price=850000, area=65, city="Warszawa",
        image_count=12, market_avg_price_per_sqm=15000,
    )
    assert score < 0.3


def test_scam_score_bounds():
    score = calculate_scam_score(
        title="A" * 50, description="B" * 100,
        price=50000, area=80, city="Warszawa",
        image_count=0, market_avg_price_per_sqm=15000,
    )
    assert 0.0 <= score <= 1.0


def test_ai_summary_contains_score():
    summary = generate_ai_summary(
        title="Test Apartment", price=600000, area=55,
        rooms=2, city="Kraków", district="Stare Miasto",
        year_built=2018, investment_score=80,
        anomaly_flag=False, scam_flag=False,
        market_avg_price_per_sqm=12000,
    )
    assert "80" in summary
    assert "Kraków" in summary


def test_ai_summary_scam_warning():
    summary = generate_ai_summary(
        title="OKAZJA!", price=50000, area=60,
        rooms=2, city="Warszawa", district="Centrum",
        year_built=1980, investment_score=10,
        anomaly_flag=True, scam_flag=True,
        market_avg_price_per_sqm=15000,
    )
    assert "CAUTION" in summary or "caution" in summary.lower()
