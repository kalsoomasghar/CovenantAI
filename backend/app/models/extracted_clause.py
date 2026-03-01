"""Extracted clause with bounding box and confidence."""
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class ExtractedClause(Base):
    __tablename__ = "extracted_clauses"

    id = Column(String(36), primary_key=True, index=True)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False, index=True)
    clause_type = Column(String(128), nullable=False, index=True)  # e.g. Negative Covenants, EBITDA Definition
    extracted_value = Column(Text, nullable=False)
    original_paragraph = Column(Text, nullable=True)
    page_number = Column(Integer, nullable=False)
    bbox_x = Column(Float, nullable=True)
    bbox_y = Column(Float, nullable=True)
    bbox_width = Column(Float, nullable=True)
    bbox_height = Column(Float, nullable=True)
    confidence_score = Column(Integer, nullable=False)  # 0-100
    validation_status = Column(String(32), nullable=True)  # passed, failed, pending
    validation_message = Column(Text, nullable=True)
    reviewed_by_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    edited_value = Column(Text, nullable=True)  # human-in-the-loop override
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    document = relationship("Document", back_populates="extracted_clauses")
