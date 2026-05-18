"""Pydantic schemas for Property API."""
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl, model_validator


# ─────────────────────────────────────────────
# Base
# ─────────────────────────────────────────────
class PropertyBase(BaseModel):
    title: str
    description: Optional[str] = None
    property_type: Optional[str] = None
    price: Optional[float] = None
    price_currency: str = "PLN"
    area: Optional[float] = None
    rooms: Optional[int] = None
    floor: Optional[int] = None
    total_floors: Optional[int] = None
    year_built: Optional[int] = None
    city: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    url: Optional[str] = None
    image_urls: Optional[List[str]] = []


# ─────────────────────────────────────────────
# Create / Update
# ─────────────────────────────────────────────
class PropertyCreate(PropertyBase):
    external_id: str
    source: str


class PropertyUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    area: Optional[float] = None
    rooms: Optional[int] = None
    investment_score: Optional[float] = None
    ai_summary: Optional[str] = None


# ─────────────────────────────────────────────
# Read (response)
# ─────────────────────────────────────────────
class AIAnalysis(BaseModel):
    investment_score: Optional[float] = None
    anomaly_flag: bool = False
    anomaly_z_score: Optional[float] = None
    scam_score: float = 0.0
    scam_flag: bool = False
    ai_summary: Optional[str] = None
    ai_tags: Optional[List[str]] = []

    class Config:
        from_attributes = True


class PropertyRead(PropertyBase):
    id: uuid.UUID
    external_id: str
    source: str
    price_per_sqm: Optional[float] = None
    investment_score: Optional[float] = None
    anomaly_flag: bool = False
    anomaly_z_score: Optional[float] = None
    scam_score: float = 0.0
    scam_flag: bool = False
    ai_summary: Optional[str] = None
    ai_tags: Optional[List[str]] = []
    is_duplicate: bool = False
    scraped_at: datetime
    updated_at: datetime
    analyzed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PropertyDetail(PropertyRead):
    """Full detail view including listing metadata."""
    listed_at: Optional[datetime] = None
    content_hash: Optional[str] = None


# ─────────────────────────────────────────────
# List / Pagination
# ─────────────────────────────────────────────
class PaginatedProperties(BaseModel):
    items: List[PropertyRead]
    total: int
    page: int
    page_size: int
    pages: int


# ─────────────────────────────────────────────
# Filters
# ─────────────────────────────────────────────
class PropertyFilters(BaseModel):
    city: Optional[str] = None
    district: Optional[str] = None
    source: Optional[str] = None
    property_type: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_area: Optional[float] = None
    max_area: Optional[float] = None
    min_rooms: Optional[int] = None
    max_rooms: Optional[int] = None
    min_investment_score: Optional[float] = None
    anomaly_only: bool = False
    scam_alerts_only: bool = False
    sort_by: str = "scraped_at"
    sort_order: str = "desc"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ─────────────────────────────────────────────
# Analytics
# ─────────────────────────────────────────────
class MarketOverview(BaseModel):
    total_listings: int
    active_cities: int
    avg_price_per_sqm: float
    median_price: float
    anomalies_detected: int
    scam_alerts: int
    top_city: Optional[str] = None
    data_sources: List[str] = []


class CityStats(BaseModel):
    city: str
    count: int
    avg_price: float
    avg_price_per_sqm: float
    min_price: float
    max_price: float


class PriceHistogramBucket(BaseModel):
    bucket_start: float
    bucket_end: float
    count: int


class HeatmapPoint(BaseModel):
    lat: float
    lng: float
    weight: float  # normalized price per sqm
    city: Optional[str] = None
    price_per_sqm: Optional[float] = None


# ─────────────────────────────────────────────
# Search
# ─────────────────────────────────────────────
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    city: Optional[str] = None
    top_k: int = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    property: PropertyRead
    score: float
    match_reason: str
