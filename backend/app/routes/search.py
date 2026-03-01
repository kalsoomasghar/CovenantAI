"""Natural language portfolio search."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.search import SearchQuery, SearchResult, SearchResultItem
from app.services.search_service import semantic_search

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResult)
async def search(
    body: SearchQuery,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    results = await semantic_search(db, body.query, limit=body.limit)
    return SearchResult(
        query=body.query,
        results=[SearchResultItem(**r) for r in results],
    )
