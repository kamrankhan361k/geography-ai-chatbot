from fastapi import APIRouter

from app.api.v1.countries import router as countries_router
from app.api.v1.culture import router as culture_router
from app.api.v1.economy import router as economy_router
from app.api.v1.history import router as history_router
from app.api.v1.infrastructure import router as infrastructure_router
from app.api.v1.movies import router as movies_router
from app.api.v1.people import router as people_router
from app.api.v1.chat import router as chat_router
from app.api.v1.compare import router as compare_router
from app.api.v1.current_events import router as current_events_router
from app.api.v1.rag import router as rag_router
from app.api.v1.geographic_entities import router as geographic_entities_router

api_router = APIRouter()
api_router.include_router(countries_router)
api_router.include_router(history_router)
api_router.include_router(culture_router)
api_router.include_router(economy_router)
api_router.include_router(infrastructure_router)
api_router.include_router(people_router)
api_router.include_router(movies_router)
api_router.include_router(chat_router)
api_router.include_router(compare_router)
api_router.include_router(rag_router)
api_router.include_router(current_events_router)
api_router.include_router(geographic_entities_router)
