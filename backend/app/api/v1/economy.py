from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.economy import CurrencyOut, EconomyOut, TradeOut
from app.services.economy_service import EconomyService

router = APIRouter(prefix="/countries", tags=["economy"])


@router.get("/{identifier}/economy", response_model=EconomyOut)
def get_economy(identifier: str, db: Session = Depends(get_db)) -> EconomyOut:
    return EconomyService(db).economy(identifier)


@router.get("/{identifier}/currency", response_model=CurrencyOut)
def get_currency(identifier: str, db: Session = Depends(get_db)) -> CurrencyOut:
    return EconomyService(db).currency(identifier)


@router.get("/{identifier}/trade", response_model=TradeOut)
def get_trade(
    identifier: str,
    direction: str | None = Query(default=None, pattern="^(export|import)$"),
    db: Session = Depends(get_db),
) -> TradeOut:
    return EconomyService(db).trade(identifier, direction)
