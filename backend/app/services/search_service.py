"""Semantic search service."""
import uuid
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.property import Property
from app.services.ai_service import search_engine
from app.services.property_service import PropertyService
from app.schemas.property import SearchResult, PropertyRead
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.prop_svc = PropertyService(db)

    async def rebuild_index(self) -> int:
        """Rebuild TF-IDF search index from all properties."""
        props = await self.prop_svc.get_all_for_analysis()
        prop_dicts = [
            {
                "id": str(p.id),
                "title": p.title or "",
                "description": p.description or "",
                "city": p.city or "",
                "district": p.district or "",
                "property_type": p.property_type or "",
                "rooms": p.rooms,
                "area": p.area,
            }
            for p in props
        ]
        search_engine.build_index(prop_dicts)
        logger.info("search_index_rebuilt", count=len(props))
        return len(props)

    async def search(
        self,
        query: str,
        city: str = None,
        top_k: int = 10,
    ) -> List[SearchResult]:
        """Search properties using TF-IDF semantic similarity."""
        if not search_engine._is_fitted:
            await self.rebuild_index()

        results = search_engine.search(query, top_k=top_k * 2)
        if not results:
            return []

        prop_ids = [uuid.UUID(r[0]) for r, _ in [(r, s) for r, s in results]]
        score_map = {r[0]: r[1] for r in results}

        props = await self.prop_svc.search_by_ids(prop_ids)

        # Filter by city if specified
        if city:
            props = [p for p in props if p.city and city.lower() in p.city.lower()]

        # Sort by score and limit
        props.sort(key=lambda p: score_map.get(str(p.id), 0), reverse=True)
        props = props[:top_k]

        return [
            SearchResult(
                property=PropertyRead.model_validate(p),
                score=round(score_map.get(str(p.id), 0), 4),
                match_reason=f"Semantic match on: '{query}'",
            )
            for p in props
        ]
