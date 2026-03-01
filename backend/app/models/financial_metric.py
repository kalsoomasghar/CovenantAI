"""Financial metrics and validation results."""
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class FinancialMetric(Base):
    __tablename__ = "financial_metrics"

    id = Column(String(36), primary_key=True, index=True)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False, index=True)
    metric_name = Column(String(128), nullable=False)  # e.g. Total Debt, EBITDA, Interest Coverage Ratio
    extracted_value = Column(Text, nullable=True)
    numeric_value = Column(Float, nullable=True)
    unit = Column(String(32), nullable=True)  # e.g. USD, ratio
    page_number = Column(Integer, nullable=True)
    validation_passed = Column(String(10), nullable=True)  # true/false
    validation_message = Column(Text, nullable=True)
    confidence_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    document = relationship("Document", back_populates="financial_metrics")
