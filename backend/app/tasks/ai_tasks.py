"""Celery AI analysis tasks."""
import asyncio
import statistics
from datetime import datetime, timezone

from app.tasks.celery_app import celery_app
from app.utils.logger import get_logger

logger = get_logger(__name__)


def run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, name="app.tasks.ai_tasks.analyze_all_properties", max_retries=2)
def analyze_all_properties(self):
    """Run AI analysis on all unanalyzed properties."""
    return run_async(_analyze_all_async())


async def _analyze_all_async():
    from app.database import AsyncSessionLocal
    from app.services.property_service import PropertyService
    from app.services.ai_service import (
        calculate_investment_score,
        detect_price_anomaly,
        calculate_scam_score,
        generate_ai_summary,
        search_engine,
    )
    from app.config import settings

    async with AsyncSessionLocal() as db:
        svc = PropertyService(db)
        props = await svc.get_all_for_analysis()
        if not props:
            return {"analyzed": 0}

        # Build city stats for market comparison
        city_stats_rows = await svc.get_city_stats()
        city_avg = {r["city"]: float(r["avg_price_per_sqm"] or 0) for r in city_stats_rows if r["city"]}
        city_std = {r["city"]: float(r["std_price_per_sqm"] or 1000) for r in city_stats_rows if r["city"]}

        # Build search index
        prop_dicts = [
            {"id": str(p.id), "title": p.title or "", "description": p.description or "",
             "city": p.city or "", "district": p.district or "",
             "property_type": p.property_type or "", "rooms": p.rooms, "area": p.area}
            for p in props
        ]
        search_engine.build_index(prop_dicts)

        analyzed = 0
        for prop in props:
            try:
                city = prop.city or ""
                market_avg = city_avg.get(city)
                market_std = city_std.get(city, 1000)
                image_count = len(prop.image_urls or [])

                # Investment score
                inv_score = calculate_investment_score(
                    price=prop.price, area=prop.area, rooms=prop.rooms,
                    city=prop.city, district=prop.district, year_built=prop.year_built,
                    floor=prop.floor, total_floors=prop.total_floors,
                    market_avg_price_per_sqm=market_avg, image_count=image_count,
                )

                # Anomaly detection
                anomaly_flag, z_score = False, 0.0
                if prop.price_per_sqm and market_avg and market_std:
                    anomaly_flag, z_score = detect_price_anomaly(
                        prop.price_per_sqm, market_avg, market_std,
                        threshold=settings.ai_anomaly_threshold,
                    )

                # Scam detection
                scam_score = calculate_scam_score(
                    title=prop.title or "", description=prop.description,
                    price=prop.price, area=prop.area, city=prop.city,
                    image_count=image_count, market_avg_price_per_sqm=market_avg,
                )
                scam_flag = scam_score >= settings.ai_scam_score_threshold

                # AI summary
                summary = generate_ai_summary(
                    title=prop.title or "", price=prop.price, area=prop.area,
                    rooms=prop.rooms, city=prop.city, district=prop.district,
                    year_built=prop.year_built, investment_score=inv_score,
                    anomaly_flag=anomaly_flag, scam_flag=scam_flag,
                    market_avg_price_per_sqm=market_avg,
                )

                # Tags
                tags = []
                if inv_score >= 75:
                    tags.append("top-investment")
                if anomaly_flag and z_score < 0:
                    tags.append("price-deal")
                if scam_flag:
                    tags.append("verify-listing")
                if prop.year_built and (datetime.now().year - prop.year_built) <= 3:
                    tags.append("new-build")

                # Embedding
                text = f"{prop.title} {prop.description or ''} {prop.city or ''}"
                embedding = search_engine.get_embedding(text)

                await svc.update_ai_analysis(
                    property_id=prop.id,
                    investment_score=inv_score,
                    anomaly_flag=anomaly_flag,
                    anomaly_z_score=z_score,
                    scam_score=scam_score,
                    scam_flag=scam_flag,
                    ai_summary=summary,
                    ai_tags=tags,
                    embedding=embedding,
                )
                analyzed += 1

            except Exception as e:
                logger.error("ai_analysis_error", property_id=str(prop.id), error=str(e))

        await db.commit()

    logger.info("ai_analysis_complete", analyzed=analyzed)
    return {"analyzed": analyzed}
