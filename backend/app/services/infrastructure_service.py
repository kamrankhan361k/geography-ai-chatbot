from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.infrastructure import InfrastructureRepository
from app.schemas.infrastructure import (
    AirportOut,
    InfrastructureOut,
    InternetOut,
    PortOut,
    RailwaysOut,
    RoadsOut,
    UniversityOut,
)


class InfrastructureService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.infra = InfrastructureRepository(db)

    def airports(self, identifier: str, international_only: bool = False) -> list[AirportOut]:
        country = self.countries.get_by_identifier(identifier)
        return [
            AirportOut.model_validate(a)
            for a in self.infra.airports(country.id, international_only)
        ]

    def infrastructure(self, identifier: str) -> InfrastructureOut:
        country = self.countries.get_by_identifier(identifier)
        railways = self.infra.railways(country.id)
        roads = self.infra.roads(country.id)
        return InfrastructureOut(
            country=country.name,
            airports=[AirportOut.model_validate(a) for a in self.infra.airports(country.id)],
            railways=RailwaysOut.model_validate(railways) if railways else None,
            roads=RoadsOut.model_validate(roads) if roads else None,
            ports=[PortOut.model_validate(p) for p in self.infra.ports(country.id)],
        )

    def universities(
        self, identifier: str, public_only: bool = False, major_only: bool = False
    ) -> list[UniversityOut]:
        country = self.countries.get_by_identifier(identifier)
        return [
            UniversityOut.model_validate(u)
            for u in self.infra.universities(country.id, public_only, major_only)
        ]

    def internet(self, identifier: str) -> InternetOut:
        country = self.countries.get_by_identifier(identifier)
        stat = self.infra.latest_internet(country.id)
        if stat is None:
            return InternetOut(
                country=country.name,
                note="Reliable data for this field is not currently available in the knowledge base.",
            )
        out = InternetOut.model_validate(stat)
        out.country = country.name
        return out
