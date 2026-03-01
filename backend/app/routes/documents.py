"""Document upload, list, get, structured-data, trigger processing."""
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse, DocumentDetailResponse
from app.services.document_service import (
    create_document,
    get_document,
    list_documents,
    update_document_status,
    save_upload_file,
)
from app.services.extraction_service import run_full_extraction_pipeline, get_structured_data
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    entity_name: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF file required")
    content = await file.read()
    size = len(content)
    if size > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File too large (max {settings.max_upload_mb}MB)")
    doc = await create_document(db, file.filename, size, entity_name, user)
    path = doc.file_path
    await save_upload_file(path, content)
    await update_document_status(db, doc.id, "processing")
    try:
        await run_full_extraction_pipeline(db, doc)
        await update_document_status(db, doc.id, "completed", page_count=doc.page_count or 3)
    except Exception as e:
        await update_document_status(db, doc.id, "failed")
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
    await db.commit()
    # Refresh doc for response
    doc = await get_document(db, doc.id)
    if not doc:
        raise HTTPException(status_code=500, detail="Document not found after processing")
    return DocumentResponse(
        id=doc.id,
        filename=doc.filename,
        file_path=doc.file_path,
        file_size_bytes=doc.file_size_bytes,
        entity_name=doc.entity_name,
        status=doc.status,
        page_count=doc.page_count,
        uploader_id=doc.uploader_id,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
    )


@router.get("", response_model=list[DocumentResponse])
async def list_docs(skip: int = 0, limit: int = 50, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    docs = await list_documents(db, skip=skip, limit=limit)
    return [
        DocumentResponse(
            id=d.id,
            filename=d.filename,
            file_path=d.file_path,
            file_size_bytes=d.file_size_bytes,
            entity_name=d.entity_name,
            status=d.status,
            page_count=d.page_count,
            uploader_id=d.uploader_id,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in docs
    ]


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_doc(document_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    doc = await get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    from sqlalchemy import select, func
    from app.models.extracted_clause import ExtractedClause
    from app.models.financial_metric import FinancialMetric
    c = await db.execute(select(func.count(ExtractedClause.id)).where(ExtractedClause.document_id == document_id))
    clause_count = c.scalar() or 0
    m = await db.execute(select(func.count(FinancialMetric.id)).where(FinancialMetric.document_id == document_id))
    metric_count = m.scalar() or 0
    return DocumentDetailResponse(
        id=doc.id,
        filename=doc.filename,
        file_path=doc.file_path,
        file_size_bytes=doc.file_size_bytes,
        entity_name=doc.entity_name,
        status=doc.status,
        page_count=doc.page_count,
        uploader_id=doc.uploader_id,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        extracted_clauses_count=clause_count,
        financial_metrics_count=metric_count,
    )


@router.get("/{document_id}/file")
async def get_document_file(document_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    doc = await get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    from pathlib import Path
    if not Path(doc.file_path).exists():
        raise HTTPException(status_code=404, detail="File not found on server")
    return FileResponse(doc.file_path, filename=doc.filename, media_type="application/pdf")


@router.get("/{document_id}/structured-data")
async def get_structured(document_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    doc = await get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return await get_structured_data(db, document_id)
