"""Property ORM model."""
import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Property(Base):
    __tablename__ = "properties"

    # Primary key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    # Source identification
    external_id: Mapped[str] = mapped_column(String(255), index=True)
    source: Mapped[str] = mapped_column(String(50), index=True)  # otodom, olx, etc.
    url: Mapped[Optional[str]] = mapped_column(Text)

    # Basic info
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[Optional[str]] = mapped_column(Text)
    property_type: Mapped[Optional[str]] = mapped_column(String(50))  # apartment, house, etc.

    # Pricing
    price: Mapped[Optional[float]] = mapped_column(Float, index=True)
    price_currency: Mapped[str] = mapped_column(String(10), default="PLN")
    price_per_sqm: Mapped[Optional[float]] = mapped_column(Float, index=True)

    # Physical attributes
    area: Mapped[Optional[float]] = mapped_column(Float)  # m²
    rooms: Mapped[Optional[int]] = mapped_column(Integer)
    floor: Mapped[Optional[int]] = mapped_column(Integer)
    total_floors: Mapped[Optional[int]] = mapped_column(Integer)
    year_built: Mapped[Optional[int]] = mapped_column(Integer)

    # Location
    city: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    district: Mapped[Optional[str]] = mapped_column(String(100))
    address: Mapped[Optional[str]] = mapped_column(Text)
    latitude: Mapped[Optional[float]] = mapped_column(Float)
    longitude: Mapped[Optional[float]] = mapped_column(Float)

    # Media
    image_urls: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list)

    # AI Analysis
    investment_score: Mapped[Optional[float]] = mapped_column(Float, index=True)  # 0-100
    anomaly_flag: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    anomaly_z_score: Mapped[Optional[float]] = mapped_column(Float)
    scam_score: Mapped[float] = mapped_column(Float, default=0.0)  # 0-1
    scam_flag: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    ai_summary: Mapped[Optional[str]] = mapped_column(Text)
    ai_tags: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list)

    # Embedding for semantic search (stored as JSON array)
    embedding: Mapped[Optional[List[float]]] = mapped_column(JSONB)

    # Deduplication
    content_hash: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False)
    duplicate_of: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))

    # Timestamps
    listed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    scraped_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    analyzed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Composite indexes for common queries
    __table_args__ = (
        Index("ix_properties_city_price", "city", "price"),
        Index("ix_properties_source_external", "source", "external_id", unique=True),
        Index("ix_properties_investment", "investment_score", "anomaly_flag"),
    )

    def __repr__(self) -> str:
        return f"<Property id={self.id} city={self.city} price={self.price}>"
