"""Vector storage (assignment section 24).

Chunks + embeddings persist in the main database (document_chunks table).
Retrieval computes cosine similarity in Python - appropriate for a
course-scale knowledge base. TODO (Phase 12): pgvector / FAISS for scale.
"""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.rag import DocumentChunk, KnowledgeDocument
from app.rag.chunker import chunk_text


class SQLVectorStore:
    def __init__(self, db: Session, embedder):
        self.db = db
        self.embedder = embedder

    def add_document(
        self,
        title: str,
        content: str,
        category: str | None = None,
        source: str | None = None,
        file_path: str | None = None,
        max_chars: int = 900,
    ) -> int:
        """Ingest one document: clean -> chunk -> embed -> persist. Idempotent
        per (file_path or title): previous copy is replaced."""
        if file_path:
            existing = self.db.execute(
                select(KnowledgeDocument).where(KnowledgeDocument.file_path == file_path)
            ).scalars().first()
        else:
            existing = self.db.execute(
                select(KnowledgeDocument).where(KnowledgeDocument.title == title)
            ).scalars().first()
        if existing:
            self.db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == existing.id))
            doc = existing
            doc.title, doc.category, doc.source = title, category, source
        else:
            doc = KnowledgeDocument(title=title, category=category, source=source, file_path=file_path)
            self.db.add(doc)
            self.db.flush()

        chunks = chunk_text(content, max_chars=max_chars)
        embeddings = self.embedder.embed(chunks)
        for idx, (text, vec) in enumerate(zip(chunks, embeddings)):
            self.db.add(DocumentChunk(
                document_id=doc.id, chunk_index=idx, content=text,
                embedding=vec, token_count=len(text.split()),
            ))
        self.db.flush()
        return len(chunks)

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[tuple[DocumentChunk, float]]:
        rows = self.db.execute(select(DocumentChunk)).scalars().all()
        scored = [
            (chunk, self.embedder.cosine(query_embedding, chunk.embedding))
            for chunk in rows
        ]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
