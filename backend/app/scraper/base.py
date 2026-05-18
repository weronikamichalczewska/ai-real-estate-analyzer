"""Abstract base scraper class."""
import abc
from typing import Any, AsyncGenerator, Dict, List, Optional

from app.schemas.property import PropertyCreate
from app.scraper.utils import RateLimiter, random_delay
from app.utils.logger import get_logger

logger = get_logger(__name__)


class BaseScraper(abc.ABC):
    """
    Abstract base scraper. All portal scrapers must extend this class.
    
    Lifecycle:
        1. __aenter__: Initialize browser/session
        2. scrape(): Orchestrate full scraping run
        3. fetch_listing_urls(): Get all listing URLs from index pages
        4. parse_listing(): Extract data from a single listing page
        5. normalize(): Convert raw data to PropertyCreate schema
        6. __aexit__: Cleanup browser/session
    """

    SOURCE_NAME: str = "base"

    def __init__(self, rate: float = 1.5, burst: int = 3, demo_mode: bool = True):
        self.rate_limiter = RateLimiter(rate=rate, burst=burst)
        self.demo_mode = demo_mode
        self._scraped_count = 0
        self._error_count = 0

    async def __aenter__(self):
        await self._setup()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._teardown()

    async def _setup(self) -> None:
        """Override to initialize browser/session resources."""
        pass

    async def _teardown(self) -> None:
        """Override to cleanup browser/session resources."""
        pass

    @abc.abstractmethod
    async def fetch_listing_urls(self, city: str, max_pages: int = 5) -> List[str]:
        """Fetch listing URLs from search/index pages."""
        ...

    @abc.abstractmethod
    async def parse_listing(self, url: str) -> Optional[Dict[str, Any]]:
        """Parse a single listing page and return raw data dict."""
        ...

    @abc.abstractmethod
    def normalize(self, raw: Dict[str, Any]) -> Optional[PropertyCreate]:
        """Normalize raw scraped data into PropertyCreate schema."""
        ...

    async def scrape(
        self,
        cities: Optional[List[str]] = None,
        max_pages: int = 3,
    ) -> AsyncGenerator[PropertyCreate, None]:
        """
        Main scraping orchestrator. Yields PropertyCreate objects.
        
        Args:
            cities: List of cities to scrape. Uses defaults if None.
            max_pages: Max index pages per city.
        """
        target_cities = cities or self.default_cities()
        logger.info(
            "scraper_start",
            source=self.SOURCE_NAME,
            cities=target_cities,
            demo_mode=self.demo_mode,
        )

        for city in target_cities:
            try:
                urls = await self.fetch_listing_urls(city, max_pages=max_pages)
                logger.info("scraper_urls_found", source=self.SOURCE_NAME, city=city, count=len(urls))

                for url in urls:
                    try:
                        await random_delay(0.8, 2.0)
                        raw = await self.parse_listing(url)
                        if not raw:
                            continue

                        property_data = self.normalize(raw)
                        if property_data:
                            self._scraped_count += 1
                            yield property_data

                    except Exception as e:
                        self._error_count += 1
                        logger.error("scraper_listing_error", url=url, error=str(e))

            except Exception as e:
                logger.error("scraper_city_error", city=city, error=str(e))

        logger.info(
            "scraper_done",
            source=self.SOURCE_NAME,
            scraped=self._scraped_count,
            errors=self._error_count,
        )

    def default_cities(self) -> List[str]:
        return ["warszawa", "krakow", "wroclaw", "gdansk", "poznan"]

    @property
    def stats(self) -> Dict[str, int]:
        return {"scraped": self._scraped_count, "errors": self._error_count}
