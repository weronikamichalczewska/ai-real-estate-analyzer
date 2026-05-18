"""Celery scraping tasks."""
import asyncio
from typing import List, Optional

from app.tasks.celery_app import celery_app
from app.utils.logger import get_logger

logger = get_logger(__name__)


def run_async(coro):
    """Run an async coroutine from a sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, name="app.tasks.scraping_tasks.scrape_all_sources", max_retries=3)
def scrape_all_sources(self, cities: Optional[List[str]] = None):
    """Fan-out scraping across all configured sources."""
    logger.info("scrape_all_sources_started", cities=cities)
    results = {}
    for source in ["otodom", "olx"]:
        try:
            result = scrape_source.delay(source=source, cities=cities)
            results[source] = result.id
        except Exception as e:
            logger.error("scrape_source_dispatch_error", source=source, error=str(e))
            results[source] = f"error: {str(e)}"
    return results


@celery_app.task(bind=True, name="app.tasks.scraping_tasks.scrape_source", max_retries=2)
def scrape_source(self, source: str, cities: Optional[List[str]] = None):
    """Scrape a single source and store results."""
    return run_async(_scrape_source_async(source, cities))


async def _scrape_source_async(source: str, cities: Optional[List[str]] = None):
    from app.database import AsyncSessionLocal
    from app.services.property_service import PropertyService
    from app.config import settings

    demo_mode = settings.demo_mode
    scraper_cls = _get_scraper(source)
    if not scraper_cls:
        return {"error": f"Unknown source: {source}"}

    created_count = 0
    skipped_count = 0

    async with AsyncSessionLocal() as db:
        svc = PropertyService(db)
        async with scraper_cls(demo_mode=demo_mode) as scraper:
            async for prop_data in scraper.scrape(cities=cities):
                try:
                    _, created = await svc.upsert(prop_data)
                    if created:
                        created_count += 1
                    else:
                        skipped_count += 1
                except Exception as e:
                    logger.error("property_store_error", error=str(e))
        await db.commit()

    logger.info(
        "scrape_source_done",
        source=source,
        created=created_count,
        skipped=skipped_count,
    )
    return {"source": source, "created": created_count, "skipped": skipped_count}


def _get_scraper(source: str):
    if source == "otodom":
        from app.scraper.otodom import OtodomScraper
        return OtodomScraper
    elif source == "olx":
        from app.scraper.olx import OlxScraper
        return OlxScraper
    return None
