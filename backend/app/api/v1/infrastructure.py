from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.infrastructure import (
    AirportOut,
    InfrastructureOut,
    InternetOut,
    UniversityOut,
)
from app.services.infrastructure_service import InfrastructureService

router = APIRouter(prefix="/countries", tags=["infrastructure"])


@router.get("/{identifier}/infrastructure", response_model=InfrastructureOut)
def get_infrastructure(identifier: str, db: Session = Depends(get_db)) -> InfrastructureOut:
    return InfrastructureService(db).infrastructure(identifier)


@router.get("/{identifier}/airports", response_model=list[AirportOut])
def get_airports(
    identifier: str,
    international_only: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[AirportOut]:
    return InfrastructureService(db).airports(identifier, international_only)


@router.get("/{identifier}/universities", response_model=list[UniversityOut])
def get_universities(
    identifier: str,
    public_only: bool = Query(default=False),
    major_only: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[UniversityOut]:
    return InfrastructureService(db).universities(identifier, public_only, major_only)


@router.get("/{identifier}/internet", response_model=InternetOut)
def get_internet(identifier: str, db: Session = Depends(get_db)) -> InternetOut:
    return InfrastructureService(db).internet(identifier)
