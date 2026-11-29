from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.history import HistoryOut, IndependenceOut
from app.services.history_service import HistoryService

router = APIRouter(prefix="/countries", tags=["history"])


@router.get("/{identifier}/history", response_model=HistoryOut)
def get_history(identifier: str, db: Session = Depends(get_db)) -> HistoryOut:
    return HistoryService(db).history(identifier)


@router.get("/{identifier}/independence", response_model=IndependenceOut)
def get_independence(identifier: str, db: Session = Depends(get_db)) -> IndependenceOut:
    return HistoryService(db).independence(identifier)
