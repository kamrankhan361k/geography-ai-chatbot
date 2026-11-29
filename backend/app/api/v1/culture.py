from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.culture import CultureOut, FestivalOut, FoodOut, LandmarkOut, TraditionOut
from app.services.culture_service import CultureService

router = APIRouter(prefix="/countries", tags=["culture"])


@router.get("/{identifier}/food", response_model=list[FoodOut])
def get_food(
    identifier: str,
    category: str | None = Query(default=None),
    limit: int | None = Query(default=None, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[FoodOut]:
    return CultureService(db).food(identifier, category, limit)


@router.get("/{identifier}/culture", response_model=CultureOut)
def get_culture(identifier: str, db: Session = Depends(get_db)) -> CultureOut:
    return CultureService(db).culture(identifier)


@router.get("/{identifier}/festivals", response_model=list[FestivalOut])
def get_festivals(identifier: str, db: Session = Depends(get_db)) -> list[FestivalOut]:
    return CultureService(db).festivals(identifier)


@router.get("/{identifier}/traditions", response_model=list[TraditionOut])
def get_traditions(identifier: str, db: Session = Depends(get_db)) -> list[TraditionOut]:
    return CultureService(db).traditions(identifier)


@router.get("/{identifier}/landmarks", response_model=list[LandmarkOut])
def get_landmarks(
    identifier: str,
    type: str | None = Query(default=None),
    unesco_only: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[LandmarkOut]:
    return CultureService(db).landmarks(identifier, type, unesco_only)
