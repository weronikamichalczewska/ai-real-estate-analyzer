"""
AI Analysis Service.

Provides:
- Investment score (0-100)
- Price anomaly detection (z-score)
- Scam listing detection
- AI-generated property summaries
- TF-IDF embeddings for semantic search
"""
import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ─────────────────────────────────────────────
# Investment Score
# ─────────────────────────────────────────────

# Price per sqm benchmarks (PLN) — used when no market data available
CITY_BENCHMARKS: Dict[str, float] = {
    "warszawa": 15000,
    "kraków": 12000,
    "wrocław": 11000,
    "gdańsk": 11500,
    "gdynia": 11000,
    "sopot": 18000,
    "poznań": 10000,
    "łódź": 7000,
    "katowice": 8000,
    "default": 10000,
}

DESIRABLE_DISTRICTS: Dict[str, List[str]] = {
    "warszawa": ["mokotów", "żoliborz", "wola", "śródmieście", "ochota", "ursynów", "wilanów"],
    "kraków": ["stare miasto", "kazimierz", "salwator", "zwierzyniec", "krowodrza"],
    "wrocław": ["śródmieście", "stare miasto", "krzyki", "fabryczna"],
    "gdańsk": ["śródmieście", "wrzeszcz", "przymorze", "oliwa"],
    "sopot": ["centrum", "dolny sopot"],
    "poznań": ["centrum", "jeżyce", "stare miasto", "wilda"],
}


def calculate_investment_score(
    price: Optional[float],
    area: Optional[float],
    rooms: Optional[int],
    city: Optional[str],
    district: Optional[str],
    year_built: Optional[int],
    floor: Optional[int],
    total_floors: Optional[int],
    market_avg_price_per_sqm: Optional[float] = None,
    image_count: int = 0,
) -> float:
    """
    Calculate investment score from 0 to 100.

    Weighted factors:
    - Price vs market benchmark (30 pts)
    - Location desirability (20 pts)
    - Property age/condition (15 pts)
    - Layout efficiency (15 pts)
    - Floor position (10 pts)
    - Listing quality (10 pts)
    """
    score = 0.0
    city_lower = (city or "").lower()

    # 1. Price vs market (30 pts)
    if price and area and area > 0:
        price_per_sqm = price / area
        benchmark = market_avg_price_per_sqm or CITY_BENCHMARKS.get(city_lower, CITY_BENCHMARKS["default"])
        ratio = price_per_sqm / benchmark
        if ratio <= 0.7:
            score += 30
        elif ratio <= 0.85:
            score += 25
        elif ratio <= 1.0:
            score += 20
        elif ratio <= 1.15:
            score += 12
        elif ratio <= 1.30:
            score += 5
        else:
            score += 0

    # 2. Location desirability (20 pts)
    desirable = DESIRABLE_DISTRICTS.get(city_lower, [])
    district_lower = (district or "").lower()
    if district_lower and any(d in district_lower for d in desirable):
        score += 20
    else:
        score += 8  # Not premium but not zero

    # 3. Property age (15 pts)
    if year_built:
        age = datetime.now().year - year_built
        if age <= 3:
            score += 15
        elif age <= 10:
            score += 12
        elif age <= 20:
            score += 9
        elif age <= 40:
            score += 6
        else:
            score += 3

    # 4. Layout efficiency (15 pts) — rooms per sqm
    if area and rooms:
        sqm_per_room = area / rooms
        if 15 <= sqm_per_room <= 25:
            score += 15
        elif 12 <= sqm_per_room <= 30:
            score += 10
        else:
            score += 5

    # 5. Floor position (10 pts)
    if floor is not None and total_floors:
        if floor == 0:  # ground — less desirable usually
            score += 4
        elif floor == total_floors:  # top floor — penthouse potential
            score += 8
        elif 1 <= floor <= total_floors - 1:
            score += 10

    # 6. Listing quality (10 pts)
    if image_count >= 8:
        score += 10
    elif image_count >= 4:
        score += 7
    elif image_count >= 1:
        score += 3

    return round(min(max(score, 0), 100), 1)


# ─────────────────────────────────────────────
# Price Anomaly Detection
# ─────────────────────────────────────────────

def detect_price_anomaly(
    price_per_sqm: float,
    city_avg: float,
    city_std: float,
    threshold: float = 2.0,
) -> Tuple[bool, float]:
    """
    Detect price anomaly using z-score.

    Returns (is_anomaly, z_score).
    Negative z-score = price is below average (potential deal or scam).
    Positive z-score = price is above average (overpriced).
    """
    if city_std == 0:
        return False, 0.0
    z_score = (price_per_sqm - city_avg) / city_std
    is_anomaly = abs(z_score) > threshold
    return is_anomaly, round(z_score, 3)


# ─────────────────────────────────────────────
# Scam Detection
# ─────────────────────────────────────────────

SCAM_KEYWORDS = [
    "pilnie sprzedam", "wyjeżdżam za granicę", "tylko wiadomość prywatna",
    "nie dzwonić", "platność gotówką", "przelew zagraniczny", "western union",
    "urgent sale", "leaving country", "too good to be true", "okazja życia",
    "jedyna taka oferta", "super cena bez negocjacji",
]

SCAM_TITLE_PATTERNS = [
    r"okazja!+",
    r"super\s+cena",
    r"pilnie!+",
    r"cena\s+do\s+negocjacji",
    r"!!!",
]


def calculate_scam_score(
    title: str,
    description: Optional[str],
    price: Optional[float],
    area: Optional[float],
    city: Optional[str],
    image_count: int,
    market_avg_price_per_sqm: Optional[float] = None,
) -> float:
    """
    Calculate scam probability score from 0.0 to 1.0.

    Checks:
    - Suspicious keywords in title/description
    - Price significantly below market
    - No images
    - Excessive punctuation/caps
    """
    score = 0.0
    title_lower = title.lower()
    desc_lower = (description or "").lower()
    full_text = f"{title_lower} {desc_lower}"

    # Keyword checks (each adds 0.15)
    for kw in SCAM_KEYWORDS:
        if kw in full_text:
            score += 0.15

    # Title pattern checks (each adds 0.1)
    for pattern in SCAM_TITLE_PATTERNS:
        if re.search(pattern, title_lower):
            score += 0.10

    # No images
    if image_count == 0:
        score += 0.25

    # Price far below market
    if price and area and area > 0 and market_avg_price_per_sqm:
        ppsqm = price / area
        ratio = ppsqm / market_avg_price_per_sqm
        if ratio < 0.4:
            score += 0.35
        elif ratio < 0.55:
            score += 0.20

    # Excessive caps in title
    caps_ratio = sum(1 for c in title if c.isupper()) / max(len(title), 1)
    if caps_ratio > 0.5:
        score += 0.10

    return round(min(score, 1.0), 3)


# ─────────────────────────────────────────────
# AI Summary Generator
# ─────────────────────────────────────────────

def generate_ai_summary(
    title: str,
    price: Optional[float],
    area: Optional[float],
    rooms: Optional[int],
    city: Optional[str],
    district: Optional[str],
    year_built: Optional[int],
    investment_score: Optional[float],
    anomaly_flag: bool,
    scam_flag: bool,
    market_avg_price_per_sqm: Optional[float] = None,
) -> str:
    """Generate an AI-style property summary."""
    parts = []

    # Header
    if scam_flag:
        parts.append("⚠️ **CAUTION: This listing shows multiple indicators of a potentially fraudulent offer.** Independent verification is strongly recommended before any financial commitment.")
    elif investment_score and investment_score >= 75:
        parts.append("🏆 **Excellent Investment Opportunity.** This property stands out as a high-value listing in the current market.")
    elif investment_score and investment_score >= 55:
        parts.append("✅ **Good Investment Potential.** This property offers solid value with above-average market characteristics.")
    else:
        parts.append("📊 **Market-Rate Listing.** This property is priced in line with local market conditions.")

    # Location context
    if city and district:
        parts.append(f"Located in **{district}, {city}**, this property benefits from the area's established infrastructure and amenities.")
    elif city:
        parts.append(f"Located in **{city}**.")

    # Price analysis
    if price and area and area > 0:
        ppsqm = price / area
        parts.append(f"Listed at **{price:,.0f} PLN** ({ppsqm:,.0f} PLN/m²) for **{area:.0f} m²**.")
        if market_avg_price_per_sqm:
            diff_pct = ((ppsqm - market_avg_price_per_sqm) / market_avg_price_per_sqm) * 100
            if diff_pct < -10:
                parts.append(f"Price is **{abs(diff_pct):.1f}% below** the local market average — a potential bargain.")
            elif diff_pct > 15:
                parts.append(f"Price is **{diff_pct:.1f}% above** the local market average.")

    # Property details
    details = []
    if rooms:
        details.append(f"{rooms} room{'s' if rooms != 1 else ''}")
    if year_built:
        age = datetime.now().year - year_built
        if age <= 5:
            details.append("brand new construction")
        elif age <= 15:
            details.append("modern construction")
        elif age <= 40:
            details.append("mid-century building")
        else:
            details.append("historic building")
    if details:
        parts.append(f"Features: {', '.join(details)}.")

    # Anomaly note
    if anomaly_flag and not scam_flag:
        parts.append("📉 Price anomaly detected — verify with a local agent before proceeding.")

    # Score summary
    if investment_score is not None:
        parts.append(f"**AI Investment Score: {investment_score:.0f}/100.**")

    return " ".join(parts)


# ─────────────────────────────────────────────
# TF-IDF Semantic Search
# ─────────────────────────────────────────────

class SemanticSearchEngine:
    """TF-IDF based semantic search over property listings."""

    def __init__(self):
        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            stop_words=None,  # Polish/English mixed — keep all tokens
            sublinear_tf=True,
        )
        self._matrix = None
        self._property_ids: List[str] = []
        self._is_fitted = False

    def build_index(self, properties: List[Dict[str, Any]]) -> None:
        """Build TF-IDF index from list of property dicts."""
        if not properties:
            return
        self._property_ids = [str(p["id"]) for p in properties]
        corpus = [self._build_document(p) for p in properties]
        self._matrix = self._vectorizer.fit_transform(corpus)
        self._is_fitted = True
        logger.info("semantic_index_built", count=len(properties))

    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Search and return list of (property_id, score) tuples."""
        if not self._is_fitted or self._matrix is None:
            return []
        query_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._matrix).flatten()
        top_indices = scores.argsort()[::-1][:top_k]
        return [
            (self._property_ids[i], float(scores[i]))
            for i in top_indices
            if scores[i] > 0.01
        ]

    def get_embedding(self, text: str) -> List[float]:
        """Get TF-IDF vector for a document (for storage)."""
        if not self._is_fitted:
            return []
        vec = self._vectorizer.transform([text])
        arr = vec.toarray()[0]
        # Store top-100 non-zero features only (sparse representation)
        nz_indices = arr.nonzero()[0]
        top_k = min(100, len(nz_indices))
        result = [0.0] * min(100, self._vectorizer.max_features)
        for idx in nz_indices[:top_k]:
            if idx < len(result):
                result[idx] = float(arr[idx])
        return result

    def _build_document(self, p: Dict[str, Any]) -> str:
        parts = [
            p.get("title", ""),
            p.get("description", "") or "",
            p.get("city", "") or "",
            p.get("district", "") or "",
            p.get("property_type", "") or "",
            f"{p.get('rooms', '')} pokoje" if p.get("rooms") else "",
            f"{p.get('area', '')} m2" if p.get("area") else "",
        ]
        return " ".join(str(x) for x in parts if x)


# Singleton instance
search_engine = SemanticSearchEngine()
