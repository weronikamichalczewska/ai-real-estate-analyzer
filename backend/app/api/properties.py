"""Properties REST API endpoints."""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.property import (
    PropertyDetail,
    PropertyFilters,
    PropertyRead,
    PaginatedProperties,
    SearchRequest,
    SearchResult,
)
from app.services.property_service import PropertyService
from app.services.search_service import SearchService

router = APIRouter(prefix="/properties", tags=["Properties"])


@router.get("", response_model=PaginatedProperties)
async def list_properties(
    city: Optional[str] = None,
    district: Optional[str] = None,
    source: Optional[str] = None,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_area: Optional[float] = None,
    max_area: Optional[float] = None,
    min_rooms: Optional[int] = None,
    max_rooms: Optional[int] = None,
    min_investment_score: Optional[float] = None,
    anomaly_only: bool = False,
    scam_alerts_only: bool = False,
    sort_by: str = "scraped_at",
    sort_order: str = "desc",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    filters = PropertyFilters(
        city=city, district=district, source=source, property_type=property_type,
        min_price=min_price, max_price=max_price, min_area=min_area, max_area=max_area,
        min_rooms=min_rooms, max_rooms=max_rooms, min_investment_score=min_investment_score,
        anomaly_only=anomaly_only, scam_alerts_only=scam_alerts_only,
        sort_by=sort_by, sort_order=sort_order, page=page, page_size=page_size,
    )
    svc = PropertyService(db)
    items, total = await svc.list_properties(filters)
    pages = max(1, -(-total // page_size))  # ceiling division
    return PaginatedProperties(
        items=[PropertyRead.model_validate(p) for p in items],
        total=total, page=page, page_size=page_size, pages=pages,
    )


@router.get("/search", response_model=list[SearchResult])
async def search_properties(
    q: str = Query(..., min_length=1, max_length=500),
    city: Optional[str] = None,
    top_k: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    svc = SearchService(db)
    return await svc.search(query=q, city=city, top_k=top_k)


@router.get("/{property_id}", response_model=PropertyDetail)
async def get_property(
    property_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    svc = PropertyService(db)
    prop = await svc.get_by_id(property_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return PropertyDetail.model_validate(prop)


@router.post("/scrape", status_code=202)
async def trigger_scrape(
    cities: Optional[list[str]] = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """Trigger an async scraping job via Celery."""
    try:
        from app.tasks.scraping_tasks import scrape_all_sources
        task = scrape_all_sources.delay(cities=cities)
        return {"task_id": task.id, "status": "queued", "message": "Scraping started"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
