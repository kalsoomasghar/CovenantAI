"""Document model for uploaded PDFs."""
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class DocumentStatus(str, enum.Enum):
    uploaded = "uploaded"
    processing = "processing"
    completed = "completed"
    needs_review = "needs_review"
    failed = "failed"


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, index=True)
    filename = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    entity_name = Column(String(255), nullable=True)
    status = Column(String(32), default=DocumentStatus.uploaded.value, nullable=False)
    page_count = Column(Integer, nullable=True)
    uploader_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_json = Column(Text, nullable=True)  # flexible metadata

    uploader = relationship("User", back_populates="documents")
    extracted_clauses = relationship("ExtractedClause", back_populates="document", cascade="all, delete-orphan")
    financial_metrics = relationship("FinancialMetric", back_populates="document", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="document", cascade="all, delete-orphan")
    embeddings = relationship("Embedding", back_populates="document", cascade="all, delete-orphan")
