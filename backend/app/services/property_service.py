"""Property CRUD and business logic service."""
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import func, select, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.property import Property
from app.schemas.property import PropertyCreate, PropertyFilters, PropertyUpdate
from app.utils.dedup import compute_content_hash, is_fuzzy_duplicate
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PropertyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: PropertyCreate) -> Property:
        """Create a property, compute price_per_sqm and content hash."""
        price_per_sqm = None
        if data.price and data.area and data.area > 0:
            price_per_sqm = round(data.price / data.area, 2)

        content_hash = compute_content_hash(
            data.title, data.price, data.area, data.city
        )

        prop = Property(
            **data.model_dump(exclude={"price_per_sqm"}),
            price_per_sqm=price_per_sqm,
            content_hash=content_hash,
        )
        self.db.add(prop)
        await self.db.flush()
        await self.db.refresh(prop)
        logger.info("property_created", id=str(prop.id), source=prop.source)
        return prop

    async def get_by_id(self, property_id: uuid.UUID) -> Optional[Property]:
        result = await self.db.execute(
            select(Property).where(Property.id == property_id)
        )
        return result.scalar_one_or_none()

    async def get_by_external_id(self, source: str, external_id: str) -> Optional[Property]:
        result = await self.db.execute(
            select(Property).where(
                Property.source == source,
                Property.external_id == external_id,
            )
        )
        return result.scalar_one_or_none()

    async def exists(self, source: str, external_id: str) -> bool:
        return await self.get_by_external_id(source, external_id) is not None

    async def upsert(self, data: PropertyCreate) -> Tuple[Property, bool]:
        """Create or update a property. Returns (property, created)."""
        existing = await self.get_by_external_id(data.source, data.external_id)
        if existing:
            return existing, False
        prop = await self.create(data)
        return prop, True

    async def list_properties(self, filters: PropertyFilters) -> Tuple[List[Property], int]:
        """List with filtering, sorting, pagination."""
        stmt = select(Property).where(Property.is_duplicate == False)

        # Apply filters
        if filters.city:
            stmt = stmt.where(Property.city.ilike(f"%{filters.city}%"))
        if filters.district:
            stmt = stmt.where(Property.district.ilike(f"%{filters.district}%"))
        if filters.source:
            stmt = stmt.where(Property.source == filters.source)
        if filters.property_type:
            stmt = stmt.where(Property.property_type == filters.property_type)
        if filters.min_price is not None:
            stmt = stmt.where(Property.price >= filters.min_price)
        if filters.max_price is not None:
            stmt = stmt.where(Property.price <= filters.max_price)
        if filters.min_area is not None:
            stmt = stmt.where(Property.area >= filters.min_area)
        if filters.max_area is not None:
            stmt = stmt.where(Property.area <= filters.max_area)
        if filters.min_rooms is not None:
            stmt = stmt.where(Property.rooms >= filters.min_rooms)
        if filters.max_rooms is not None:
            stmt = stmt.where(Property.rooms <= filters.max_rooms)
        if filters.min_investment_score is not None:
            stmt = stmt.where(Property.investment_score >= filters.min_investment_score)
        if filters.anomaly_only:
            stmt = stmt.where(Property.anomaly_flag == True)
        if filters.scam_alerts_only:
            stmt = stmt.where(Property.scam_flag == True)

        # Count total
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()

        # Sort
        sort_col = getattr(Property, filters.sort_by, Property.scraped_at)
        if filters.sort_order == "asc":
            stmt = stmt.order_by(sort_col.asc())
        else:
            stmt = stmt.order_by(sort_col.desc())

        # Paginate
        offset = (filters.page - 1) * filters.page_size
        stmt = stmt.offset(offset).limit(filters.page_size)

        result = await self.db.execute(stmt)
        items = list(result.scalars().all())
        return items, total

    async def update_ai_analysis(
        self,
        property_id: uuid.UUID,
        investment_score: Optional[float] = None,
        anomaly_flag: Optional[bool] = None,
        anomaly_z_score: Optional[float] = None,
        scam_score: Optional[float] = None,
        scam_flag: Optional[bool] = None,
        ai_summary: Optional[str] = None,
        ai_tags: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None,
    ) -> None:
        values: dict = {"analyzed_at": datetime.now(timezone.utc)}
        if investment_score is not None:
            values["investment_score"] = investment_score
        if anomaly_flag is not None:
            values["anomaly_flag"] = anomaly_flag
        if anomaly_z_score is not None:
            values["anomaly_z_score"] = anomaly_z_score
        if scam_score is not None:
            values["scam_score"] = scam_score
        if scam_flag is not None:
            values["scam_flag"] = scam_flag
        if ai_summary is not None:
            values["ai_summary"] = ai_summary
        if ai_tags is not None:
            values["ai_tags"] = ai_tags
        if embedding is not None:
            values["embedding"] = embedding

        await self.db.execute(
            update(Property).where(Property.id == property_id).values(**values)
        )

    async def mark_duplicate(self, property_id: uuid.UUID, original_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Property)
            .where(Property.id == property_id)
            .values(is_duplicate=True, duplicate_of=original_id)
        )

    async def get_all_for_analysis(self) -> List[Property]:
        """Get all non-duplicate properties for bulk AI analysis."""
        result = await self.db.execute(
            select(Property).where(Property.is_duplicate == False)
        )
        return list(result.scalars().all())

    async def get_city_stats(self) -> List[dict]:
        """Get price statistics grouped by city."""
        result = await self.db.execute(
            select(
                Property.city,
                func.count(Property.id).label("count"),
                func.avg(Property.price_per_sqm).label("avg_price_per_sqm"),
                func.avg(Property.price).label("avg_price"),
                func.min(Property.price).label("min_price"),
                func.max(Property.price).label("max_price"),
                func.stddev(Property.price_per_sqm).label("std_price_per_sqm"),
            )
            .where(
                Property.is_duplicate == False,
                Property.price_per_sqm.isnot(None),
                Property.city.isnot(None),
            )
            .group_by(Property.city)
            .order_by(func.count(Property.id).desc())
        )
        return [row._asdict() for row in result.all()]

    async def get_heatmap_data(self) -> List[Property]:
        result = await self.db.execute(
            select(Property).where(
                Property.latitude.isnot(None),
                Property.longitude.isnot(None),
                Property.price_per_sqm.isnot(None),
                Property.is_duplicate == False,
            )
        )
        return list(result.scalars().all())

    async def search_by_ids(self, ids: List[uuid.UUID]) -> List[Property]:
        if not ids:
            return []
        result = await self.db.execute(
            select(Property).where(Property.id.in_(ids))
        )
        return list(result.scalars().all())
