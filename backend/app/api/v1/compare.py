from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.exceptions import CountryNotFoundError
from app.database.session import get_db
from app.schemas.comparison import CompareRequest, ComparisonOut
from app.services.comparison_service import ComparisonService

router = APIRouter(tags=["compare"])


@router.post("/compare", response_model=ComparisonOut)
def compare(request: CompareRequest, db: Session = Depends(get_db)) -> ComparisonOut:
    try:
        return ComparisonService(db).compare(request.country_a, request.country_b)
    except CountryNotFoundError as exc:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail={"error": "unknown_country", "identifier": exc.identifier,
                    "suggestions": exc.suggestions},
        )
