from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FinancialMetricResponse(BaseModel):
    id: str
    document_id: str
    metric_name: str
    extracted_value: Optional[str] = None
    numeric_value: Optional[float] = None
    unit: Optional[str] = None
    page_number: Optional[int] = None
    validation_passed: Optional[str] = None
    validation_message: Optional[str] = None
    confidence_score: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
