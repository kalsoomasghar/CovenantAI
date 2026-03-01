from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class DocumentStatusEnum(str, Enum):
    uploaded = "uploaded"
    processing = "processing"
    completed = "completed"
    needs_review = "needs_review"
    failed = "failed"


class DocumentCreate(BaseModel):
    entity_name: Optional[str] = None


class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_path: str
    file_size_bytes: Optional[int] = None
    entity_name: Optional[str] = None
    status: str
    page_count: Optional[int] = None
    uploader_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentDetailResponse(DocumentResponse):
    extracted_clauses_count: Optional[int] = 0
    financial_metrics_count: Optional[int] = 0
