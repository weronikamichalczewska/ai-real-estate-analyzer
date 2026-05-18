"""Analytics aggregation service."""
import statistics
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.property import Property
from app.services.property_service import PropertyService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.prop_svc = PropertyService(db)

    async def get_market_overview(self) -> Dict[str, Any]:
        """Dashboard summary statistics."""
        city_stats = await self.prop_svc.get_city_stats()
        all_props = await self.prop_svc.get_all_for_analysis()

        total = len(all_props)
        prices = [p.price for p in all_props if p.price]
        ppsqm_vals = [p.price_per_sqm for p in all_props if p.price_per_sqm]
        anomalies = sum(1 for p in all_props if p.anomaly_flag)
        scam_alerts = sum(1 for p in all_props if p.scam_flag)
        cities = list({p.city for p in all_props if p.city})
        sources = list({p.source for p in all_props if p.source})
        top_city = city_stats[0]["city"] if city_stats else None

        return {
            "total_listings": total,
            "active_cities": len(cities),
            "avg_price_per_sqm": round(statistics.mean(ppsqm_vals), 0) if ppsqm_vals else 0,
            "median_price": round(statistics.median(prices), 0) if prices else 0,
            "anomalies_detected": anomalies,
            "scam_alerts": scam_alerts,
            "top_city": top_city,
            "data_sources": sources,
        }

    async def get_city_breakdown(self) -> List[Dict[str, Any]]:
        """Per-city price statistics."""
        stats = await self.prop_svc.get_city_stats()
        return [
            {
                "city": row["city"],
                "count": row["count"],
                "avg_price": round(float(row["avg_price"] or 0), 0),
                "avg_price_per_sqm": round(float(row["avg_price_per_sqm"] or 0), 0),
                "min_price": round(float(row["min_price"] or 0), 0),
                "max_price": round(float(row["max_price"] or 0), 0),
            }
            for row in stats
        ]

    async def get_price_distribution(self, city: Optional[str] = None, buckets: int = 10) -> List[Dict[str, Any]]:
        """Price histogram data."""
        all_props = await self.prop_svc.get_all_for_analysis()
        prices = [
            p.price for p in all_props
            if p.price and (not city or (p.city or "").lower() == city.lower())
        ]
        if not prices:
            return []

        min_p, max_p = min(prices), max(prices)
        if min_p == max_p:
            return [{"bucket_start": min_p, "bucket_end": max_p, "count": len(prices)}]

        bucket_size = (max_p - min_p) / buckets
        result = []
        for i in range(buckets):
            start = min_p + i * bucket_size
            end = start + bucket_size
            count = sum(1 for p in prices if start <= p < end)
            result.append({
                "bucket_start": round(start, 0),
                "bucket_end": round(end, 0),
                "count": count,
            })
        return result

    async def get_heatmap_data(self) -> List[Dict[str, Any]]:
        """Geo points with price weight for map heatmap."""
        props = await self.prop_svc.get_heatmap_data()
        if not props:
            return []

        all_ppsqm = [p.price_per_sqm for p in props if p.price_per_sqm]
        if not all_ppsqm:
            return []

        max_ppsqm = max(all_ppsqm)
        return [
            {
                "lat": p.latitude,
                "lng": p.longitude,
                "weight": round((p.price_per_sqm or 0) / max_ppsqm, 3),
                "city": p.city,
                "price_per_sqm": round(p.price_per_sqm or 0, 0),
            }
            for p in props
        ]

    async def get_top_investments(self, limit: int = 10) -> List[Property]:
        """Top properties by investment score."""
        from sqlalchemy import select
        from app.models.property import Property as PropModel
        result = await self.db.execute(
            select(PropModel)
            .where(
                PropModel.investment_score.isnot(None),
                PropModel.is_duplicate == False,
                PropModel.scam_flag == False,
            )
            .order_by(PropModel.investment_score.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_price_trends(self) -> List[Dict[str, Any]]:
        """Mock monthly trend data (based on scraped_at)."""
        from sqlalchemy import select, func, extract
        from app.models.property import Property as PropModel

        result = await self.db.execute(
            select(
                func.date_trunc("day", PropModel.scraped_at).label("day"),
                func.avg(PropModel.price_per_sqm).label("avg_ppsqm"),
                func.count(PropModel.id).label("count"),
            )
            .where(PropModel.price_per_sqm.isnot(None))
            .group_by(func.date_trunc("day", PropModel.scraped_at))
            .order_by(func.date_trunc("day", PropModel.scraped_at))
        )
        return [
            {
                "date": str(row.day)[:10] if row.day else None,
                "avg_price_per_sqm": round(float(row.avg_ppsqm or 0), 0),
                "count": row.count,
            }
            for row in result.all()
        ]
