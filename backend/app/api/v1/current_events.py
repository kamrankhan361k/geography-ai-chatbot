from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.current_events import CurrentEventOut
from app.services.current_events_service import CurrentEventsService

router = APIRouter(prefix="/countries", tags=["current-events"])

VALID_CATEGORIES = {
    "politics", "economy", "diplomacy", "international relations",
    "military/conflict", "natural disasters", "science", "technology",
    "infrastructure", "sports", "culture", "elections", "government actions",
}


@router.get("/{identifier}/current-events", response_model=list[CurrentEventOut])
def get_current_events(
    identifier: str,
    category: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[CurrentEventOut]:
    if category and category not in VALID_CATEGORIES:
        from fastapi import HTTPException

        raise HTTPException(status_code=422, detail=f"category must be one of {sorted(VALID_CATEGORIES)}")
    return CurrentEventsService(db).latest(identifier, category, limit)
