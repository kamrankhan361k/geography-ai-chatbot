from pydantic import BaseModel, Field


class RAGQueryRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=4, ge=1, le=10)


class RAGQueryResponse(BaseModel):
    answer: str
    sources: list[dict] = []
    chunks_used: int = 0
    best_score: float = 0.0


class DocumentIngestRequest(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    category: str | None = None
    source: str | None = None
