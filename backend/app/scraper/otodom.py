"""Otodom.pl scraper with demo mode fallback."""
import random
import re
import uuid
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from app.schemas.property import PropertyCreate
from app.scraper.base import BaseScraper
from app.scraper.user_agents import get_random_user_agent
from app.scraper.utils import with_retry, random_delay
from app.utils.logger import get_logger

logger = get_logger(__name__)

OTODOM_DEMO_LISTINGS = [
    {"external_id": "oto-waw-001", "title": "Nowoczesne mieszkanie 3 pokoje, Mokotów", "description": "Piękne, jasne mieszkanie w cichej okolicy Mokotowa. 3 pokoje, duży balkon, parking podziemny. Blisko metro.", "price": 890000, "area": 68.5, "rooms": 3, "floor": 4, "total_floors": 10, "city": "Warszawa", "district": "Mokotów", "address": "ul. Puławska, Warszawa", "latitude": 52.1905, "longitude": 21.0100, "year_built": 2019, "image_urls": ["https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800"], "url": "https://www.otodom.pl/oferty/oto-waw-001", "property_type": "apartment"},
    {"external_id": "oto-waw-002", "title": "Kawalerka na Woli – idealna pod inwestycję", "description": "Kompaktowe mieszkanie 1-pokojowe, wykończone pod klucz, klimatyzacja. Blisko Rondo Daszyńskiego.", "price": 420000, "area": 28.0, "rooms": 1, "floor": 2, "total_floors": 6, "city": "Warszawa", "district": "Wola", "address": "ul. Kasprzaka, Warszawa", "latitude": 52.2280, "longitude": 20.9780, "year_built": 2021, "image_urls": ["https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800"], "url": "https://www.otodom.pl/oferty/oto-waw-002", "property_type": "apartment"},
    {"external_id": "oto-waw-003", "title": "Dom jednorodzinny, Ursynów – ogród 400m²", "description": "Przestronny dom wolnostojący, 5 pokoi, 2 łazienki, garaż. Cicha ulica, doskonała komunikacja.", "price": 1850000, "area": 180.0, "rooms": 5, "floor": 0, "total_floors": 2, "city": "Warszawa", "district": "Ursynów", "address": "ul. Ciszewska, Warszawa", "latitude": 52.1470, "longitude": 21.0620, "year_built": 2010, "image_urls": ["https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800"], "url": "https://www.otodom.pl/oferty/oto-waw-003", "property_type": "house"},
    {"external_id": "oto-krak-001", "title": "Apartament z widokiem na Wawel – Stare Miasto", "description": "Wyjątkowy apartament w sercu Krakowa. Historyczna kamienica po remoncie. 2 pokoje, drewniane podłogi.", "price": 760000, "area": 55.0, "rooms": 2, "floor": 3, "total_floors": 4, "city": "Kraków", "district": "Stare Miasto", "address": "ul. Grodzka, Kraków", "latitude": 50.0574, "longitude": 19.9400, "year_built": 1910, "image_urls": ["https://images.unsplash.com/photo-1512918728675-ed5a9ecdebfd?w=800"], "url": "https://www.otodom.pl/oferty/oto-krak-001", "property_type": "apartment"},
    {"external_id": "oto-krak-002", "title": "Nowe mieszkanie 4 pokoje – Bronowice", "description": "Nowe budownictwo deweloperskie. 4 pokoje, 2 balkony, komórka, parking. Doskonała komunikacja z centrum.", "price": 680000, "area": 78.0, "rooms": 4, "floor": 1, "total_floors": 5, "city": "Kraków", "district": "Bronowice", "address": "ul. Malczewskiego, Kraków", "latitude": 50.0750, "longitude": 19.8940, "year_built": 2023, "image_urls": ["https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800"], "url": "https://www.otodom.pl/oferty/oto-krak-002", "property_type": "apartment"},
    {"external_id": "oto-wro-001", "title": "Klimatyczny loft w centrum Wrocławia", "description": "Loft w zrewitalizowanej fabryce. Wysokie sufity 4.2m, cegła, otwarta przestrzeń. 2 pokoje, antresola.", "price": 520000, "area": 62.0, "rooms": 2, "floor": 2, "total_floors": 3, "city": "Wrocław", "district": "Śródmieście", "address": "ul. Świdnicka, Wrocław", "latitude": 51.1053, "longitude": 17.0265, "year_built": 1920, "image_urls": ["https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?w=800"], "url": "https://www.otodom.pl/oferty/oto-wro-001", "property_type": "apartment"},
    {"external_id": "oto-gda-001", "title": "Penthouse z widokiem na morze – Gdynia", "description": "Luksusowy penthouse na 8. piętrze. Panoramiczny widok na Zatokę Gdańską. 3 pokoje, 2 tarasy, smart home.", "price": 2100000, "area": 120.0, "rooms": 3, "floor": 8, "total_floors": 8, "city": "Gdynia", "district": "Śródmieście", "address": "al. Jana Pawła II, Gdynia", "latitude": 54.5189, "longitude": 18.5305, "year_built": 2022, "image_urls": ["https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800"], "url": "https://www.otodom.pl/oferty/oto-gda-001", "property_type": "apartment"},
    {"external_id": "oto-gda-002", "title": "Mieszkanie 2 pokoje, Gdańsk Zaspa", "description": "Funkcjonalne mieszkanie, 2 pokoje, piwnica, balkon południowy. Spokojne osiedle, blisko szkół.", "price": 498000, "area": 47.5, "rooms": 2, "floor": 3, "total_floors": 10, "city": "Gdańsk", "district": "Zaspa", "address": "ul. Pilotów, Gdańsk", "latitude": 54.3967, "longitude": 18.6030, "year_built": 1985, "image_urls": ["https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=800"], "url": "https://www.otodom.pl/oferty/oto-gda-002", "property_type": "apartment"},
    {"external_id": "oto-poz-001", "title": "Nowe osiedle, mieszkanie 3 pokoje – Jeżyce", "description": "Nowoczesne budownictwo, świetna lokalizacja. 3 pokoje, taras, 2 miejsca parkingowe.", "price": 615000, "area": 72.0, "rooms": 3, "floor": 2, "total_floors": 6, "city": "Poznań", "district": "Jeżyce", "address": "ul. Szamarzewskiego, Poznań", "latitude": 52.4140, "longitude": 16.9000, "year_built": 2024, "image_urls": ["https://images.unsplash.com/photo-1484154218962-a197022b5858?w=800"], "url": "https://www.otodom.pl/oferty/oto-poz-001", "property_type": "apartment"},
    {"external_id": "oto-waw-004", "title": "OKAZJA! Mieszkanie 2 pokoje, Praga Południe", "description": "Sprzedam PILNIE! Cena do negocjacji. Kontakt TYLKO przez wiadomość prywatną. Nie dzwonić!", "price": 190000, "area": 45.0, "rooms": 2, "floor": 1, "total_floors": 5, "city": "Warszawa", "district": "Praga-Południe", "address": "ul. Grochowska, Warszawa", "latitude": 52.2500, "longitude": 21.0750, "year_built": 1975, "image_urls": [], "url": "https://www.otodom.pl/oferty/oto-waw-004", "property_type": "apartment"},
]


class OtodomScraper(BaseScraper):
    SOURCE_NAME = "otodom"
    BASE_URL = "https://www.otodom.pl"

    def __init__(self, demo_mode: bool = True):
        super().__init__(rate=1.0, burst=2, demo_mode=demo_mode)
        self._browser: Optional[Browser] = None
        self._playwright = None

    async def _setup(self) -> None:
        if not self.demo_mode:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(headless=True)

    async def _teardown(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def fetch_listing_urls(self, city: str, max_pages: int = 5) -> List[str]:
        if self.demo_mode:
            return [item["url"] for item in OTODOM_DEMO_LISTINGS]
        urls = []
        for page_num in range(1, max_pages + 1):
            page_url = f"{self.BASE_URL}/pl/wyniki/sprzedaz/mieszkanie/{city}?page={page_num}"
            html = await self._fetch_page(page_url)
            if not html:
                break
            page_urls = self._extract_listing_urls(html)
            if not page_urls:
                break
            urls.extend(page_urls)
            await random_delay(1.0, 3.0)
        return urls

    @with_retry(max_attempts=3, min_wait=2.0, max_wait=15.0)
    async def parse_listing(self, url: str) -> Optional[Dict[str, Any]]:
        if self.demo_mode:
            for item in OTODOM_DEMO_LISTINGS:
                if item["url"] == url:
                    return item
            return None
        html = await self._fetch_page(url)
        if not html:
            return None
        soup = BeautifulSoup(html, "lxml")
        return self._parse_otodom_page(soup, url)

    def normalize(self, raw: Dict[str, Any]) -> Optional[PropertyCreate]:
        if not raw:
            return None
        return PropertyCreate(
            external_id=raw.get("external_id", str(uuid.uuid4())),
            source=self.SOURCE_NAME,
            title=raw.get("title", ""),
            description=raw.get("description"),
            property_type=raw.get("property_type"),
            price=float(raw["price"]) if raw.get("price") else None,
            area=float(raw["area"]) if raw.get("area") else None,
            rooms=raw.get("rooms"),
            floor=raw.get("floor"),
            total_floors=raw.get("total_floors"),
            year_built=raw.get("year_built"),
            city=raw.get("city"),
            district=raw.get("district"),
            address=raw.get("address"),
            latitude=raw.get("latitude"),
            longitude=raw.get("longitude"),
            url=raw.get("url"),
            image_urls=raw.get("image_urls", []),
        )

    async def _fetch_page(self, url: str) -> Optional[str]:
        if not self._browser:
            return None
        context: BrowserContext = await self._browser.new_context(
            user_agent=get_random_user_agent(),
            viewport={"width": 1920, "height": 1080},
            locale="pl-PL",
        )
        try:
            page: Page = await context.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_timeout(random.randint(1000, 2500))
            return await page.content()
        except Exception as e:
            logger.warning("playwright_page_error", url=url, error=str(e))
            return None
        finally:
            await context.close()

    def _extract_listing_urls(self, html: str) -> List[str]:
        soup = BeautifulSoup(html, "lxml")
        urls = []
        for a_tag in soup.find_all("a", href=re.compile(r"/pl/oferty/sprzedaz/")):
            href = a_tag.get("href", "")
            urls.append(href if href.startswith("http") else f"{self.BASE_URL}{href}")
        return list(set(urls))

    def _parse_otodom_page(self, soup: BeautifulSoup, url: str) -> Optional[Dict[str, Any]]:
        try:
            title = soup.find("h1")
            title_text = title.get_text(strip=True) if title else "Unknown"
            price_el = soup.find(attrs={"data-cy": "adPageHeaderPrice"})
            price_text = price_el.get_text() if price_el else ""
            price_text = re.sub(r"[^\d,.]", "", price_text).replace(",", ".")
            price = float(price_text) if price_text else None
            return {"external_id": url.split("/")[-1], "title": title_text, "price": price, "url": url}
        except Exception as e:
            logger.error("parse_error", url=url, error=str(e))
            return None
