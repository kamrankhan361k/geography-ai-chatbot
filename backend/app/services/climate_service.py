from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.climate import Climate
from app.repositories.country import CountryRepository


@dataclass
class ClimateOut:
    country: str
    classification: str | None
    avg_annual_temp_c: float | None
    avg_annual_rainfall_mm: float | None
    rainy_season: str | None
    dry_season: str | None
    natural_hazards: list | None
    source: Any
    reference_year: int | None
    notes: str | None


class ClimateService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CountryRepository(db)

    def climate(self, identifier: str) -> ClimateOut:
        country = self.repo.get_by_identifier(identifier)
        row = self.db.scalar(select(Climate).where(Climate.country_id == country.id))
        if row is None:
            return ClimateOut(country=country.name, classification=None,
                              avg_annual_temp_c=None, avg_annual_rainfall_mm=None,
                              rainy_season=None, dry_season=None, natural_hazards=None,
                              source=None, reference_year=None,
                              notes="No climate data for this country.")
        return ClimateOut(
            country=country.name, classification=row.classification,
            avg_annual_temp_c=row.avg_annual_temp_c,
            avg_annual_rainfall_mm=row.avg_annual_rainfall_mm,
            rainy_season=row.rainy_season, dry_season=row.dry_season,
            natural_hazards=row.natural_hazards, source=row.source,
            reference_year=row.reference_year, notes=row.notes,
        )
