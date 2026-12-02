from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.culture import CultureRepository
from app.schemas.culture import (
    CultureOut,
    FestivalOut,
    FoodOut,
    LandmarkOut,
    TraditionOut,
)


class CultureService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.culture_repository = CultureRepository(db)

    def food(self, identifier: str, category: str | None = None, limit: int | None = None) -> list[FoodOut]:
        country = self.countries.get_by_identifier(identifier)
        return [FoodOut.model_validate(f) for f in self.culture_repository.foods(country.id, category, limit)]

    def festivals(self, identifier: str) -> list[FestivalOut]:
        country = self.countries.get_by_identifier(identifier)
        return [FestivalOut.model_validate(f) for f in self.culture_repository.festivals(country.id)]

    def traditions(self, identifier: str) -> list[TraditionOut]:
        country = self.countries.get_by_identifier(identifier)
        return [TraditionOut.model_validate(t) for t in self.culture_repository.traditions(country.id)]

    def landmarks(
        self, identifier: str, landmark_type: str | None = None, unesco_only: bool = False
    ) -> list[LandmarkOut]:
        country = self.countries.get_by_identifier(identifier)
        return [
            LandmarkOut.model_validate(l)
            for l in self.culture_repository.landmarks(country.id, landmark_type, unesco_only)
        ]

    def culture(self, identifier: str) -> CultureOut:
        country = self.countries.get_by_identifier(identifier)
        return CultureOut(
            country=country.name,
            festivals=self.festivals(identifier),
            traditions=self.traditions(identifier),
            landmarks=self.landmarks(identifier),
        )
