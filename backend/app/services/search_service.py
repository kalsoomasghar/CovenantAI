"""
Natural language portfolio search using pgvector.
Mock: keyword search over Embedding content and ExtractedClause until pgvector is wired.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.models.document import Document
from app.models.embedding import Embedding
from app.models.extracted_clause import ExtractedClause


async def semantic_search(db: AsyncSession, query: str, limit: int = 20) -> list[dict]:
    """
    In production: embed query with same model, search pgvector.
    Here: keyword match on content and clause_type.
    """
    q = query.lower().strip()
    # Search clauses
    r = await db.execute(
        select(ExtractedClause, Document.filename)
        .join(Document, ExtractedClause.document_id == Document.id)
        .where(
            or_(
                ExtractedClause.extracted_value.ilike(f"%{q}%"),
                ExtractedClause.clause_type.ilike(f"%{q}%"),
                ExtractedClause.original_paragraph.ilike(f"%{q}%"),
            )
        )
        .limit(limit)
    )
    rows = r.all()
    results = []
    for clause, filename in rows:
        snippet = (clause.original_paragraph or clause.extracted_value or "")[:300]
        results.append({
            "document_id": clause.document_id,
            "document_name": filename,
            "clause_type": clause.clause_type,
            "snippet": snippet,
            "page_number": clause.page_number,
            "score": 0.85,
        })
    # If no clause table match, search embeddings content
    if not results:
        r2 = await db.execute(
            select(Embedding, Document.filename)
            .join(Document, Embedding.document_id == Document.id)
            .where(Embedding.content.ilike(f"%{q}%"))
            .limit(limit)
        )
        for emb, filename in r2.all():
            results.append({
                "document_id": emb.document_id,
                "document_name": filename,
                "clause_type": emb.clause_type,
                "snippet": (emb.content or "")[:300],
                "page_number": emb.page_number,
                "score": 0.75,
            })
    return results
