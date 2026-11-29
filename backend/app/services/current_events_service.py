from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.current_events import CurrentEventsRepository
from app.schemas.current_events import CurrentEventOut


class CurrentEventsService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.events = CurrentEventsRepository(db)

    def latest(
        self,
        identifier: str,
        category: str | None = None,
        limit: int = 10,
    ) -> list[CurrentEventOut]:
        country = self.countries.get_by_identifier(identifier)
        return [
            CurrentEventOut.model_validate(e)
            for e in self.events.latest(country.id, category, limit)
        ]
