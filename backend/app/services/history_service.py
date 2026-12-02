from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.history import HistoryRepository
from app.schemas.history import (
    HistoricalEventOut,
    HistoricalPeriodOut,
    HistoryOut,
    IndependenceOut,
)


def years_since(independence_year: int | None) -> int | None:
    """DYNAMIC calculation (assignment section 8): current_year - independence_year.

    Never hard-code this value in the database.
    """
    if independence_year is None:
        return None
    return datetime.now(ZoneInfo("UTC")).year - independence_year


class HistoryService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.history_repository = HistoryRepository(db)

    def independence(self, identifier: str) -> IndependenceOut:
        country = self.countries.get_by_identifier(identifier)
        indep = self.history_repository.independence(country.id)
        if indep is None:
            return IndependenceOut(
                country=country.name,
                notes="Reliable data for this field is not currently available in the knowledge base.",
            )
        return IndependenceOut(
            country=country.name,
            independence_year=indep.independence_year,
            independence_date=indep.independence_date,
            independence_from=indep.independence_from,
            national_day=indep.national_day,
            national_day_date=indep.national_day_date,
            colonial_history=indep.colonial_history,
            years_since_independence=years_since(indep.independence_year),
            source=indep.source,
            notes=indep.notes,
        )

    def history(self, identifier: str) -> HistoryOut:
        country = self.countries.get_by_identifier(identifier)
        indep = self.history_repository.independence(country.id)
        return HistoryOut(
            country=country.name,
            independence=(
                IndependenceOut(
                    country=country.name,
                    independence_year=indep.independence_year,
                    independence_date=indep.independence_date,
                    independence_from=indep.independence_from,
                    national_day=indep.national_day,
                    national_day_date=indep.national_day_date,
                    colonial_history=indep.colonial_history,
                    years_since_independence=years_since(indep.independence_year),
                    source=indep.source,
                    notes=indep.notes,
                )
                if indep
                else None
            ),
            periods=[HistoricalPeriodOut.model_validate(p) for p in self.history_repository.periods(country.id)],
            events=[HistoricalEventOut.model_validate(e) for e in self.history_repository.events(country.id)],
        )
