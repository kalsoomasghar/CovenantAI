"""Document upload and metadata."""
import os
import uuid
import aiofiles
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.config import get_settings
from app.models.document import Document, DocumentStatus
from app.models.user import User

settings = get_settings()


async def save_upload_file(file_path: str, content: bytes) -> None:
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)


async def create_document(
    db: AsyncSession,
    filename: str,
    file_size: int,
    entity_name: str | None,
    uploader: User | None,
) -> Document:
    doc_id = str(uuid.uuid4())
    ext = Path(filename).suffix or ".pdf"
    safe_name = f"{doc_id}{ext}"
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = str(upload_dir / safe_name)
    doc = Document(
        id=doc_id,
        filename=filename,
        file_path=path,
        file_size_bytes=file_size,
        entity_name=entity_name,
        status=DocumentStatus.uploaded.value,
        uploader_id=uploader.id if uploader else None,
    )
    db.add(doc)
    await db.flush()
    return doc


async def get_document(db: AsyncSession, doc_id: str) -> Document | None:
    r = await db.execute(select(Document).where(Document.id == doc_id))
    return r.scalar_one_or_none()


async def list_documents(db: AsyncSession, skip: int = 0, limit: int = 50) -> list[Document]:
    r = await db.execute(select(Document).order_by(Document.created_at.desc()).offset(skip).limit(limit))
    return list(r.scalars().all())


async def update_document_status(db: AsyncSession, doc_id: str, status: str, page_count: int | None = None) -> None:
    doc = await get_document(db, doc_id)
    if doc:
        doc.status = status
        if page_count is not None:
            doc.page_count = page_count
        await db.flush()
