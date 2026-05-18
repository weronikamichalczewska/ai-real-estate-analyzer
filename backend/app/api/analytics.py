"""Analytics API endpoints."""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.property import MarketOverview, CityStats, PriceHistogramBucket, HeatmapPoint
from app.services.analytics_service import AnalyticsService
from app.services.property_service import PropertyService
from app.schemas.property import PropertyRead

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=MarketOverview)
async def market_overview(db: AsyncSession = Depends(get_db)):
    """Dashboard: total listings, avg prices, anomalies, cities."""
    svc = AnalyticsService(db)
    return await svc.get_market_overview()


@router.get("/cities", response_model=list[CityStats])
async def city_breakdown(db: AsyncSession = Depends(get_db)):
    """Per-city price statistics."""
    svc = AnalyticsService(db)
    rows = await svc.get_city_breakdown()
    return [CityStats(**r) for r in rows]


@router.get("/price-distribution", response_model=list[PriceHistogramBucket])
async def price_distribution(
    city: Optional[str] = None,
    buckets: int = Query(default=10, ge=3, le=30),
    db: AsyncSession = Depends(get_db),
):
    """Price histogram data."""
    svc = AnalyticsService(db)
    rows = await svc.get_price_distribution(city=city, buckets=buckets)
    return [PriceHistogramBucket(**r) for r in rows]


@router.get("/heatmap", response_model=list[HeatmapPoint])
async def heatmap_data(db: AsyncSession = Depends(get_db)):
    """Geo points for price heatmap."""
    svc = AnalyticsService(db)
    return await svc.get_heatmap_data()


@router.get("/top-investments", response_model=list[PropertyRead])
async def top_investments(
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Top properties by investment score."""
    svc = AnalyticsService(db)
    props = await svc.get_top_investments(limit=limit)
    return [PropertyRead.model_validate(p) for p in props]


@router.get("/trends")
async def price_trends(db: AsyncSession = Depends(get_db)):
    """Daily price trends."""
    svc = AnalyticsService(db)
    return await svc.get_price_trends()
