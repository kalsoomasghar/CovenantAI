"""Audit trail for extracted data and edits."""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, index=True)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=True, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(64), nullable=False)  # extraction, edit, approval, validation
    entity_type = Column(String(64), nullable=True)  # clause, financial_metric
    entity_id = Column(String(36), nullable=True)
    source_paragraph = Column(Text, nullable=True)
    extracted_value = Column(Text, nullable=True)
    previous_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    model_used = Column(String(128), nullable=True)
    validation_result = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")
