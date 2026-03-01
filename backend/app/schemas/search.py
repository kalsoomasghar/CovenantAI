from pydantic import BaseModel
from typing import Optional


class SearchQuery(BaseModel):
    query: str
    limit: int = 20


class SearchResultItem(BaseModel):
    document_id: str
    document_name: str
    clause_type: Optional[str] = None
    snippet: str
    page_number: Optional[int] = None
    score: Optional[float] = None


class SearchResult(BaseModel):
    query: str
    results: list[SearchResultItem]
