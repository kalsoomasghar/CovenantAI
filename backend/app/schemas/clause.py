from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class ExtractedClauseResponse(BaseModel):
    id: str
    document_id: str
    clause_type: str
    extracted_value: str
    original_paragraph: Optional[str] = None
    page_number: int
    bbox_x: Optional[float] = None
    bbox_y: Optional[float] = None
    bbox_width: Optional[float] = None
    bbox_height: Optional[float] = None
    confidence_score: int
    validation_status: Optional[str] = None
    validation_message: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    edited_value: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ExtractedClauseUpdate(BaseModel):
    edited_value: Optional[str] = None
    validation_status: Optional[str] = None


class ClauseWithAudit(ExtractedClauseResponse):
    audit_entries: list = []
