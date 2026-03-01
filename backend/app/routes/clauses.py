"""Extracted clauses: list, update (human-in-the-loop), audit trail."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.extracted_clause import ExtractedClause
from app.models.document import Document
from app.schemas.clause import ExtractedClauseResponse, ExtractedClauseUpdate
from app.services.audit_service import get_audit_trail_for_entity, log_edit

router = APIRouter(prefix="/clauses", tags=["clauses"])


@router.get("", response_model=list[ExtractedClauseResponse])
async def list_clauses(document_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    r = await db.execute(
        select(ExtractedClause).where(ExtractedClause.document_id == document_id).order_by(ExtractedClause.page_number, ExtractedClause.clause_type)
    )
    clauses = r.scalars().all()
    return [
        ExtractedClauseResponse(
            id=c.id,
            document_id=c.document_id,
            clause_type=c.clause_type,
            extracted_value=c.extracted_value,
            original_paragraph=c.original_paragraph,
            page_number=c.page_number,
            bbox_x=c.bbox_x,
            bbox_y=c.bbox_y,
            bbox_width=c.bbox_width,
            bbox_height=c.bbox_height,
            confidence_score=c.confidence_score,
            validation_status=c.validation_status,
            validation_message=c.validation_message,
            reviewed_at=c.reviewed_at,
            edited_value=c.edited_value,
            created_at=c.created_at,
        )
        for c in clauses
    ]


@router.patch("/{clause_id}", response_model=ExtractedClauseResponse)
async def update_clause(
    clause_id: str,
    body: ExtractedClauseUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    r = await db.execute(select(ExtractedClause).where(ExtractedClause.id == clause_id))
    clause = r.scalar_one_or_none()
    if not clause:
        raise HTTPException(status_code=404, detail="Clause not found")
    previous = clause.edited_value or clause.extracted_value
    if body.edited_value is not None:
        clause.edited_value = body.edited_value
        from datetime import datetime
        clause.reviewed_at = datetime.utcnow()
        clause.reviewed_by_id = user.id
        await log_edit(db, clause.document_id, user.id, "clause", clause_id, previous, body.edited_value)
    if body.validation_status is not None:
        clause.validation_status = body.validation_status
    await db.flush()
    return ExtractedClauseResponse(
        id=clause.id,
        document_id=clause.document_id,
        clause_type=clause.clause_type,
        extracted_value=clause.extracted_value,
        original_paragraph=clause.original_paragraph,
        page_number=clause.page_number,
        bbox_x=clause.bbox_x,
        bbox_y=clause.bbox_y,
        bbox_width=clause.bbox_width,
        bbox_height=clause.bbox_height,
        confidence_score=clause.confidence_score,
        validation_status=clause.validation_status,
        validation_message=clause.validation_message,
        reviewed_at=clause.reviewed_at,
        edited_value=clause.edited_value,
        created_at=clause.created_at,
    )


@router.get("/{clause_id}/audit-trail")
async def get_clause_audit_trail(clause_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    r = await db.execute(select(ExtractedClause).where(ExtractedClause.id == clause_id))
    if not r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Clause not found")
    entries = await get_audit_trail_for_entity(db, "clause", clause_id)
    return {"entity_id": clause_id, "entity_type": "clause", "entries": entries}
