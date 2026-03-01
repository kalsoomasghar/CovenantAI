"""Audit trail: list and format for View Audit Trail modal."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.audit_log import AuditLog
from app.models.extracted_clause import ExtractedClause


async def get_audit_trail_for_entity(
    db: AsyncSession, entity_type: str, entity_id: str
) -> list[dict]:
    r = await db.execute(
        select(AuditLog)
        .where(AuditLog.entity_type == entity_type, AuditLog.entity_id == entity_id)
        .order_by(AuditLog.created_at.desc())
    )
    logs = r.scalars().all()
    return [
        {
            "id": log.id,
            "action": log.action,
            "source_paragraph": log.source_paragraph,
            "extracted_value": log.extracted_value,
            "previous_value": log.previous_value,
            "new_value": log.new_value,
            "model_used": log.model_used,
            "validation_result": log.validation_result,
            "created_at": log.created_at.isoformat() if log.created_at else None,
            "user_id": log.user_id,
        }
        for log in logs
    ]


async def get_audit_trail_for_document(db: AsyncSession, document_id: str) -> list[dict]:
    r = await db.execute(
        select(AuditLog).where(AuditLog.document_id == document_id).order_by(AuditLog.created_at.desc())
    )
    logs = r.scalars().all()
    return [
        {
            "id": log.id,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "action": log.action,
            "source_paragraph": log.source_paragraph,
            "extracted_value": log.extracted_value,
            "previous_value": log.previous_value,
            "new_value": log.new_value,
            "model_used": log.model_used,
            "created_at": log.created_at.isoformat() if log.created_at else None,
            "user_id": log.user_id,
        }
        for log in logs
    ]


async def log_edit(
    db: AsyncSession,
    document_id: str,
    user_id: str,
    entity_type: str,
    entity_id: str,
    previous_value: str,
    new_value: str,
) -> None:
    import uuid
    log = AuditLog(
        id=str(uuid.uuid4()),
        document_id=document_id,
        user_id=user_id,
        action="edit",
        entity_type=entity_type,
        entity_id=entity_id,
        previous_value=previous_value,
        new_value=new_value,
    )
    db.add(log)
    await db.flush()
