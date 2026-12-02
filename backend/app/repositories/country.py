from difflib import get_close_matches

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import CountryNotFoundError
from app.models.country import Border, Country


class CountryRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, region: str | None = None):
        stmt = select(Country)
        if region:
            stmt = stmt.where(Country.region.ilike(region))
        return list(self.db.scalars(stmt.order_by(Country.name)).all())

    def all_names(self):
        return [name for name in self.db.scalars(select(Country.name).order_by(Country.name))]

    def get_by_identifier(self, identifier: str) -> Country:
        value = identifier.strip()
        stmt = select(Country).where(
            or_(
                Country.name.ilike(value),
                Country.iso_alpha2.ilike(value),
                Country.iso_alpha3.ilike(value),
                Country.capital.ilike(value),
            )
        )
        country = self.db.scalar(stmt)
        if country:
            return country

        names = self.all_names()
        suggestions = get_close_matches(value, names, n=5, cutoff=0.45)
        raise CountryNotFoundError(value, suggestions)

    def search(self, query: str):
        value = f"%{query.strip()}%"
        stmt = select(Country).where(
            or_(Country.name.ilike(value), Country.capital.ilike(value),
                Country.region.ilike(value), Country.iso_alpha2.ilike(value),
                Country.iso_alpha3.ilike(value))
        ).order_by(Country.name)
        return list(self.db.scalars(stmt).all())

    def neighbors(self, country: Country):
        stmt = select(Border).where(Border.country_id == country.id).order_by(Border.border_length_km.desc())
        return list(self.db.scalars(stmt).all())
