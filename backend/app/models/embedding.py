"""Embeddings for RAG / vector search (pgvector)."""
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base

# pgvector is loaded via dialect; we store vector as JSON for portability if pgvector not installed
# Production: use pgvector.Vector dimension 384 or 768


class Embedding(Base):
    __tablename__ = "embeddings"

    id = Column(String(36), primary_key=True, index=True)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    page_number = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)
    # Vector stored as comma-separated in text for compatibility; use pgvector in production
    embedding_vector = Column(Text, nullable=True)  # or use pgvector type
    clause_type = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="embeddings")
