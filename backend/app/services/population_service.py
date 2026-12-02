from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.population import Population
from app.repositories.country import CountryRepository


@dataclass
class PopulationOut:
    country: str
    year: int
    total: float | None
    density: float | None
    life_expectancy: float | None
    literacy_rate: float | None
    urban_pct: float | None
    source: Any = None
    note: str | None = None


class PopulationService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CountryRepository(db)

    def latest(self, identifier: str) -> PopulationOut:
        country = self.repo.get_by_identifier(identifier)
        row = self.db.scalar(
            select(Population).where(Population.country_id == country.id)
            .order_by(Population.year.desc())
        )
        if row is None:
            return PopulationOut(country=country.name, year=0, total=None,
                                 density=None, life_expectancy=None,
                                 literacy_rate=None, urban_pct=None,
                                 note="No population data for this country.")
        return PopulationOut(
            country=country.name, year=row.year, total=row.total,
            density=row.density, life_expectancy=row.life_expectancy,
            literacy_rate=row.literacy_rate, urban_pct=row.urban_pct,
            source=row.source,
        )
