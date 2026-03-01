from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AuditLogResponse(BaseModel):
    id: str
    document_id: Optional[str] = None
    user_id: Optional[str] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    source_paragraph: Optional[str] = None
    extracted_value: Optional[str] = None
    previous_value: Optional[str] = None
    new_value: Optional[str] = None
    model_used: Optional[str] = None
    validation_result: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
