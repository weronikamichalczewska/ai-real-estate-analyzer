"""OLX.pl real estate scraper with demo mode fallback."""
import re
import uuid
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup

from app.schemas.property import PropertyCreate
from app.scraper.base import BaseScraper
from app.scraper.utils import fetch_html, with_retry, random_delay
from app.utils.logger import get_logger

logger = get_logger(__name__)

OLX_DEMO_LISTINGS = [
    {"external_id": "olx-waw-001", "title": "Mieszkanie 2 pok. Żoliborz – zaraz przy metrze", "description": "Świetna lokalizacja, 2 pokoje, parter z ogródkiem 15m². Kamienica z 1930r po remoncie, piękne detale.", "price": 680000, "area": 52.0, "rooms": 2, "floor": 0, "total_floors": 4, "city": "Warszawa", "district": "Żoliborz", "address": "ul. Mickiewicza, Warszawa", "latitude": 52.2690, "longitude": 20.9820, "year_built": 1935, "image_urls": ["https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800"], "url": "https://www.olx.pl/d/oferta/olx-waw-001", "property_type": "apartment"},
    {"external_id": "olx-waw-002", "title": "Duże mieszkanie 5 pokoi Wilanów", "description": "Przestronne mieszkanie w prestiżowym Wilanowie. 5 pokoi, 2 łazienki, taras 30m². Osiedle zamknięte, ochrona.", "price": 1400000, "area": 130.0, "rooms": 5, "floor": 3, "total_floors": 5, "city": "Warszawa", "district": "Wilanów", "address": "ul. Klimczaka, Warszawa", "latitude": 52.1650, "longitude": 21.0880, "year_built": 2018, "image_urls": ["https://images.unsplash.com/photo-1600607687644-c7171b42498b?w=800"], "url": "https://www.olx.pl/d/oferta/olx-waw-002", "property_type": "apartment"},
    {"external_id": "olx-krak-001", "title": "Studio blisko AGH, idealne na wynajem", "description": "Mini studio 22m² dla studenta lub inwestora. Umeblowane, wszystko wliczone. Stały najemca możliwy.", "price": 320000, "area": 22.0, "rooms": 1, "floor": 2, "total_floors": 7, "city": "Kraków", "district": "Krowodrza", "address": "ul. Armii Krajowej, Kraków", "latitude": 50.0690, "longitude": 19.9070, "year_built": 2015, "image_urls": ["https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?w=800"], "url": "https://www.olx.pl/d/oferta/olx-krak-001", "property_type": "apartment"},
    {"external_id": "olx-krak-002", "title": "Dom w Krakowie Zwierzyniec z ogrodem", "description": "Urokliwy dom w zielonej części Krakowa. 4 pokoje, kominek, ogród 600m². Spokojna okolica, las w pobliżu.", "price": 1250000, "area": 140.0, "rooms": 4, "floor": 0, "total_floors": 2, "city": "Kraków", "district": "Zwierzyniec", "address": "ul. Królowej Jadwigi, Kraków", "latitude": 50.0530, "longitude": 19.9060, "year_built": 2005, "image_urls": ["https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"], "url": "https://www.olx.pl/d/oferta/olx-krak-002", "property_type": "house"},
    {"external_id": "olx-wro-002", "title": "Mieszkanie 3 pok. Wrocław Krzyki", "description": "Poszukiwane Krzyki! 3 pokoje, świeżo po remoncie generalnym. Nowa kuchnia, łazienka, okna. Garderoba.", "price": 575000, "area": 64.0, "rooms": 3, "floor": 4, "total_floors": 8, "city": "Wrocław", "district": "Krzyki", "address": "ul. Hallera, Wrocław", "latitude": 51.0820, "longitude": 17.0350, "year_built": 1978, "image_urls": ["https://images.unsplash.com/photo-1560185007-cde436f6a4d0?w=800"], "url": "https://www.olx.pl/d/oferta/olx-wro-002", "property_type": "apartment"},
    {"external_id": "olx-gda-003", "title": "Apartament nad morzem – Sopot", "description": "Klimatyczny apartament w sercu Sopotu. 2 pokoje, 5 min spacerem do plaży i molo. Idealna inwestycja AirBnB.", "price": 980000, "area": 48.0, "rooms": 2, "floor": 1, "total_floors": 3, "city": "Sopot", "district": "Centrum", "address": "ul. Bohaterów Monte Cassino, Sopot", "latitude": 54.4415, "longitude": 18.5602, "year_built": 1960, "image_urls": ["https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800"], "url": "https://www.olx.pl/d/oferta/olx-gda-003", "property_type": "apartment"},
    {"external_id": "olx-poz-002", "title": "Mieszkanie 2 pokoje blisko centrum Poznań", "description": "Dobre połączenie komunikacyjne. Mieszkanie po remoncie, gotowe do wprowadzenia. Piwnica i rower w cenie.", "price": 420000, "area": 44.0, "rooms": 2, "floor": 3, "total_floors": 6, "city": "Poznań", "district": "Centrum", "address": "ul. Głogowska, Poznań", "latitude": 52.3990, "longitude": 16.9170, "year_built": 1970, "image_urls": ["https://images.unsplash.com/photo-1554995207-c18c203602cb?w=800"], "url": "https://www.olx.pl/d/oferta/olx-poz-002", "property_type": "apartment"},
    {"external_id": "olx-lod-001", "title": "Mieszkanie 3 pokoje, Łódź Polesie", "description": "Tanie i zadbane mieszkanie w Łodzi. 3 pokoje, loggia, piwnica. Niskie koszty utrzymania, dobra komunikacja.", "price": 285000, "area": 58.0, "rooms": 3, "floor": 2, "total_floors": 4, "city": "Łódź", "district": "Polesie", "address": "ul. Srebrzyńska, Łódź", "latitude": 51.7770, "longitude": 19.4420, "year_built": 1965, "image_urls": ["https://images.unsplash.com/photo-1536376072261-38c75010e6c9?w=800"], "url": "https://www.olx.pl/d/oferta/olx-lod-001", "property_type": "apartment"},
    {"external_id": "olx-waw-003", "title": "SUPER CENA! Atrakcyjne mieszkanie Centrum", "description": "Sprzedam natychmiast! Wyjeżdżam za granicę. Cena za szybką sprzedaż. Płatność gotówką preferowana.", "price": 350000, "area": 65.0, "rooms": 3, "floor": 5, "total_floors": 8, "city": "Warszawa", "district": "Centrum", "address": "ul. Marszałkowska, Warszawa", "latitude": 52.2297, "longitude": 21.0122, "year_built": 1995, "image_urls": [], "url": "https://www.olx.pl/d/oferta/olx-waw-003", "property_type": "apartment"},
]


class OlxScraper(BaseScraper):
    SOURCE_NAME = "olx"
    BASE_URL = "https://www.olx.pl"

    def __init__(self, demo_mode: bool = True):
        super().__init__(rate=1.5, burst=3, demo_mode=demo_mode)

    async def fetch_listing_urls(self, city: str, max_pages: int = 5) -> List[str]:
        if self.demo_mode:
            return [item["url"] for item in OLX_DEMO_LISTINGS]
        urls = []
        for page_num in range(1, max_pages + 1):
            page_url = f"{self.BASE_URL}/nieruchomosci/mieszkania/sprzedaz/{city}/?page={page_num}"
            html = await fetch_html(page_url, rate_limiter=self.rate_limiter)
            if not html:
                break
            page_urls = self._extract_listing_urls(html)
            if not page_urls:
                break
            urls.extend(page_urls)
            await random_delay(1.5, 3.5)
        return urls

    @with_retry(max_attempts=3, min_wait=1.5, max_wait=10.0)
    async def parse_listing(self, url: str) -> Optional[Dict[str, Any]]:
        if self.demo_mode:
            for item in OLX_DEMO_LISTINGS:
                if item["url"] == url:
                    return item
            return None
        html = await fetch_html(url, rate_limiter=self.rate_limiter)
        if not html:
            return None
        soup = BeautifulSoup(html, "lxml")
        return self._parse_olx_page(soup, url)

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

    def _extract_listing_urls(self, html: str) -> List[str]:
        soup = BeautifulSoup(html, "lxml")
        urls = []
        for a_tag in soup.find_all("a", href=re.compile(r"/d/oferta/")):
            href = a_tag.get("href", "")
            urls.append(href if href.startswith("http") else f"{self.BASE_URL}{href}")
        return list(set(urls))

    def _parse_olx_page(self, soup: BeautifulSoup, url: str) -> Optional[Dict[str, Any]]:
        try:
            title_el = soup.find("h1", class_=re.compile(r"title"))
            title = title_el.get_text(strip=True) if title_el else "Unknown"
            price_el = soup.find(class_=re.compile(r"price"))
            price_text = price_el.get_text(strip=True) if price_el else ""
            price_digits = re.sub(r"[^\d]", "", price_text)
            price = float(price_digits) if price_digits else None
            return {"external_id": url.split("-")[-1], "title": title, "price": price, "url": url}
        except Exception as e:
            logger.error("olx_parse_error", url=url, error=str(e))
            return None
