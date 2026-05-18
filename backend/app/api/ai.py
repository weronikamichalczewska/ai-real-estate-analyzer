"""AI features API endpoints."""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.property import PropertyRead
from app.services.property_service import PropertyService

router = APIRouter(prefix="/ai", tags=["AI Analysis"])


@router.get("/anomalies", response_model=list[PropertyRead])
async def get_anomalies(
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get properties flagged as price anomalies."""
    from sqlalchemy import select
    from app.models.property import Property
    result = await db.execute(
        select(Property)
        .where(Property.anomaly_flag == True, Property.is_duplicate == False)
        .order_by(Property.anomaly_z_score.asc())
        .limit(limit)
    )
    return [PropertyRead.model_validate(p) for p in result.scalars().all()]


@router.get("/scam-alerts", response_model=list[PropertyRead])
async def get_scam_alerts(
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get properties flagged as potential scams."""
    from sqlalchemy import select
    from app.models.property import Property
    result = await db.execute(
        select(Property)
        .where(Property.scam_flag == True, Property.is_duplicate == False)
        .order_by(Property.scam_score.desc())
        .limit(limit)
    )
    return [PropertyRead.model_validate(p) for p in result.scalars().all()]


@router.get("/score/{property_id}")
async def get_investment_score(
    property_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get AI investment analysis for a specific property."""
    svc = PropertyService(db)
    prop = await svc.get_by_id(property_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return {
        "property_id": str(prop.id),
        "investment_score": prop.investment_score,
        "anomaly_flag": prop.anomaly_flag,
        "anomaly_z_score": prop.anomaly_z_score,
        "scam_score": prop.scam_score,
        "scam_flag": prop.scam_flag,
        "ai_summary": prop.ai_summary,
        "ai_tags": prop.ai_tags,
        "analyzed_at": prop.analyzed_at,
    }


@router.post("/analyze", status_code=202)
async def run_analysis():
    """Trigger batch AI analysis on all properties via Celery."""
    try:
        from app.tasks.ai_tasks import analyze_all_properties
        task = analyze_all_properties.delay()
        return {"task_id": task.id, "status": "queued", "message": "AI analysis started"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/rebuild-search-index", status_code=202)
async def rebuild_search_index(db: AsyncSession = Depends(get_db)):
    """Rebuild the semantic search index."""
    from app.services.search_service import SearchService
    svc = SearchService(db)
    count = await svc.rebuild_index()
    return {"status": "ok", "indexed": count}
