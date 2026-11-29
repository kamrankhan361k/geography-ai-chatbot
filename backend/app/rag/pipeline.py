"""RAG pipeline (assignment section 24): retrieval-augmented answering.

Generation rule (section 45): the answer is COMPOSED from retrieved chunks
and cites them; if nothing relevant is found, the pipeline says so instead
of inventing content.
"""

from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.ai.llm.mock import MockLLMProvider
from app.rag.retriever import Retriever, RetrievedChunk
from app.rag.vector_store import SQLVectorStore


@dataclass
class RAGAnswer:
    answer: str
    sources: list[dict] = field(default_factory=list)
    chunks_used: int = 0
    best_score: float = 0.0


class RAGPipeline:
    def __init__(self, db: Session, top_k: int = 4, min_score: float = 0.08):
        self.db = db
        self.retriever = Retriever(db, top_k=top_k, min_score=min_score)
        self.llm = MockLLMProvider()

    def ingest_document(self, title: str, content: str, category: str | None = None,
                        source: str | None = None, file_path: str | None = None) -> int:
        n = SQLVectorStore(self.db, self.retriever.embedder).add_document(
            title, content, category, source, file_path
        )
        self.db.commit()
        return n

    def query(self, question: str) -> RAGAnswer:
        chunks: list[RetrievedChunk] = self.retriever.retrieve(question)
        if not chunks:
            return RAGAnswer(
                answer=("I don't have a reliable source for this information in my "
                        "knowledge base yet."),
                sources=[],
                chunks_used=0,
                best_score=0.0,
            )
        best = max(c.score for c in chunks)
        lines = []
        seen = set()
        for c in chunks:
            if c.document_title not in seen:
                seen.add(c.document_title)
                lines.append(f"[{len(seen)}] {c.document_title}")
        numbered = "\n".join(lines)
        body = "\n\n".join(f"[{i+1}] {c.content}" for i, c in enumerate(chunks))
        answer = self.llm.generate(
            f"Question: {question}\n\nAnswer (from the knowledge base):\n{body}"
            f"\n\nSources:\n{numbered}"
        )
        return RAGAnswer(
            answer=answer,
            sources=[{"name": t, "type": "knowledge_base_document"} for t in sorted(seen)],
            chunks_used=len(chunks),
            best_score=best,
        )
