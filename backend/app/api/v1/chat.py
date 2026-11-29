import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatResult, ChatService
from app.services.conversation_store import ConversationStore

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])

# in-memory store; TODO(Phase 12): Redis-backed store
_store = ConversationStore()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    context_country = _store.get_context_country(request.session_id)
    context_pair = _store.get_context_pair(request.session_id)
    result: ChatResult = ChatService(db).handle(
        request.message, context_country, context_pair
    )

    for country in (result.countries or ([result.country] if result.country else [])):
        _store.update(request.session_id, country)

    logger.info(
        "chat | session=%s | intent=%s | country=%s",
        request.session_id, result.intent, result.country,
    )
    return ChatResponse(
        answer=result.answer,
        country=result.country,
        intent=result.intent,
        sources=result.sources,
        data_year=result.data_year,
        suggestions=result.suggestions,
    )
