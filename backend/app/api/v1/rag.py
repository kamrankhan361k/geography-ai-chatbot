from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.rag.pipeline import RAGPipeline
from app.schemas.rag import DocumentIngestRequest, RAGQueryRequest, RAGQueryResponse

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/query", response_model=RAGQueryResponse)
def rag_query(request: RAGQueryRequest, db: Session = Depends(get_db)) -> RAGQueryResponse:
    result = RAGPipeline(db, top_k=request.top_k).query(request.question)
    return RAGQueryResponse(
        answer=result.answer,
        sources=result.sources,
        chunks_used=result.chunks_used,
        best_score=result.best_score,
    )


@router.post("/ingest-document")
def rag_ingest_document(request: DocumentIngestRequest, db: Session = Depends(get_db)) -> dict:
    n = RAGPipeline(db).ingest_document(
        request.title, request.content, request.category, request.source
    )
    return {"status": "ok", "chunks_created": n}
