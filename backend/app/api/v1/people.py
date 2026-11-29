from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.people import PersonOut
from app.services.people_service import PeopleService

router = APIRouter(prefix="/countries", tags=["people"])


@router.get("/{identifier}/people", response_model=list[PersonOut])
def get_people(
    identifier: str,
    category: str | None = Query(default=None),
    limit: int | None = Query(default=None, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[PersonOut]:
    return PeopleService(db).list(identifier, category, limit)


@router.get("/{identifier}/actors", response_model=list[PersonOut])
def get_actors(
    identifier: str,
    limit: int | None = Query(default=None, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[PersonOut]:
    return PeopleService(db).list(identifier, "actors", limit)
