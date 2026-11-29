from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.database.session import Base


class KnowledgeDocument(Base):
    """A source document in the RAG knowledge base (assignment section 24)."""

    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True)
    title = Column(String(300), nullable=False)
    category = Column(String(100), index=True)   # geography / history / culture / economy / countries
    source = Column(String(300))
    file_path = Column(String(500))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    chunks = relationship("DocumentChunk", cascade="all, delete-orphan",
                          order_by="DocumentChunk.chunk_index")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("knowledge_documents.id"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(JSON, nullable=False)     # L2-normalized vector (list[float])
    token_count = Column(Integer)


def _utcnow():
    return datetime.now(timezone.utc)
