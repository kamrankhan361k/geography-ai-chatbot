from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.people import PeopleRepository
from app.schemas.people import PersonOut

CATEGORY_ALIASES = {
    "actor": "actors", "actress": "actors", "actors": "actors",
    "singer": "musicians", "musician": "musicians", "musicians": "musicians",
    "athlete": "athletes", "athletes": "athletes",
    "cricketer": "cricketers", "cricketers": "cricketers",
    "footballer": "footballers", "football player": "footballers",
    "scientist": "scientists", "scientists": "scientists",
    "writer": "writers", "writers": "writers", "poet": "poets", "poets": "poets",
    "politician": "politicians", "political leader": "politicians",
    "entrepreneur": "entrepreneurs", "entrepreneurs": "entrepreneurs",
    "director": "directors", "directors": "directors",
    "nobel laureate": "nobel laureates", "nobel laureates": "nobel laureates",
}


class PeopleService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.people = PeopleRepository(db)

    def list(
        self,
        identifier: str,
        category: str | None = None,
        limit: int | None = None,
    ) -> list[PersonOut]:
        country = self.countries.get_by_identifier(identifier)
        normalized = CATEGORY_ALIASES.get(category.lower(), category) if category else None
        rows = self.people.people(country.id, normalized)
        if limit:
            rows = rows[:limit]
        return [PersonOut.model_validate(p) for p in rows]
