from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.ai.embeddings.local import LocalEmbedding
from app.rag.vector_store import SQLVectorStore


@dataclass
class RetrievedChunk:
    content: str
    document_title: str
    score: float


class Retriever:
    """Retrieves only relevant chunks (assignment section 24)."""

    def __init__(self, db: Session, top_k: int = 4, min_score: float = 0.08):
        self.embedder = LocalEmbedding()
        self.store = SQLVectorStore(db, self.embedder)
        self.top_k = top_k
        self.min_score = min_score

    def retrieve(self, question: str) -> list[RetrievedChunk]:
        query_vec = self.embedder.embed([question])[0]
        hits = self.store.search(query_vec, top_k=self.top_k)
        chunks = []
        for chunk, score in hits:
            if score < self.min_score:
                continue
            chunks.append(RetrievedChunk(
                content=chunk.content,
                document_title=chunk.document.title,
                score=score,
            ))
        return chunks
