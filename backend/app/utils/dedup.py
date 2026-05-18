"""Duplicate detection utilities."""
import hashlib
import re
from difflib import SequenceMatcher
from typing import Optional


def compute_content_hash(title: str, price: Optional[float], area: Optional[float], city: Optional[str]) -> str:
    """
    Compute a content hash for deduplication.
    Combines normalized title + price + area + city.
    """
    normalized_title = _normalize_text(title)
    components = [
        normalized_title,
        str(round(price or 0, -3)),   # round to nearest 1000
        str(round(area or 0, 1)),
        (city or "").lower().strip(),
    ]
    content = "|".join(components)
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def is_fuzzy_duplicate(
    title_a: str,
    title_b: str,
    price_a: Optional[float],
    price_b: Optional[float],
    area_a: Optional[float],
    area_b: Optional[float],
    similarity_threshold: float = 0.85,
    price_tolerance_pct: float = 0.05,
    area_tolerance_pct: float = 0.05,
) -> bool:
    """
    Check if two properties are fuzzy duplicates.
    Uses title similarity + price/area proximity.
    """
    # Title similarity
    norm_a = _normalize_text(title_a)
    norm_b = _normalize_text(title_b)
    title_sim = SequenceMatcher(None, norm_a, norm_b).ratio()

    if title_sim < similarity_threshold:
        return False

    # Price check
    if price_a and price_b:
        price_diff_pct = abs(price_a - price_b) / max(price_a, price_b)
        if price_diff_pct > price_tolerance_pct:
            return False

    # Area check
    if area_a and area_b:
        area_diff_pct = abs(area_a - area_b) / max(area_a, area_b)
        if area_diff_pct > area_tolerance_pct:
            return False

    return True


def _normalize_text(text: str) -> str:
    """Normalize text for comparison."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
