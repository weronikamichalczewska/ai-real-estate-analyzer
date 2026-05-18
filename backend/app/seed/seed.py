"""
Database seed script.
Loads demo properties from all scrapers, runs AI analysis.

Usage:
    python -m app.seed.seed
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))


async def seed():
    from app.database import init_db, AsyncSessionLocal
    from app.services.property_service import PropertyService
    from app.scraper.otodom import OtodomScraper, OTODOM_DEMO_LISTINGS
    from app.scraper.olx import OlxScraper, OLX_DEMO_LISTINGS
    from app.tasks.ai_tasks import _analyze_all_async
    from app.utils.logger import get_logger

    logger = get_logger("seed")

    print("🏗  Initializing database...")
    await init_db()

    async with AsyncSessionLocal() as db:
        svc = PropertyService(db)

        print("📥 Seeding Otodom listings...")
        scraper = OtodomScraper(demo_mode=True)
        async with scraper:
            async for prop in scraper.scrape():
                _, created = await svc.upsert(prop)
                if created:
                    print(f"  ✅ Created: {prop.title[:50]}")

        print("📥 Seeding OLX listings...")
        scraper2 = OlxScraper(demo_mode=True)
        async with scraper2:
            async for prop in scraper2.scrape():
                _, created = await svc.upsert(prop)
                if created:
                    print(f"  ✅ Created: {prop.title[:50]}")

        await db.commit()

    print("\n🤖 Running AI analysis...")
    result = await _analyze_all_async()
    print(f"  ✅ Analyzed {result['analyzed']} properties")

    print("\n✨ Seed complete!")


if __name__ == "__main__":
    asyncio.run(seed())
