from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.economy import EconomyRepository
from app.schemas.economy import (
    CurrencyOut,
    EconomyOut,
    TradeItemOut,
    TradeOut,
    TradePartnerOut,
)


class EconomyService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.economy_repository = EconomyRepository(db)

    def economy(self, identifier: str) -> EconomyOut:
        country = self.countries.get_by_identifier(identifier)
        econ = self.economy_repository.latest_economy(country.id)
        if econ is None:
            return EconomyOut(
                country=country.name,
                year=0,
                notes="Reliable data for this field is not currently available in the knowledge base.",
            )
        return EconomyOut.model_validate({"country": country.name, **econ.__dict__})

    def currency(self, identifier: str) -> CurrencyOut:
        country = self.countries.get_by_identifier(identifier)
        cur = self.economy_repository.currency(country.id)
        if cur is None:
            return CurrencyOut(
                country=country.name,
                notes="Reliable data for this field is not currently available in the knowledge base.",
            )
        return CurrencyOut.model_validate({"country": country.name, **cur.__dict__})

    def trade(self, identifier: str, direction: str | None = None) -> TradeOut:
        if direction not in (None, "export", "import"):
            from fastapi import HTTPException

            raise HTTPException(status_code=422, detail="direction must be 'export' or 'import'")
        country = self.countries.get_by_identifier(identifier)
        return TradeOut(
            country=country.name,
            direction=direction or "all",
            items=[TradeItemOut.model_validate(i) for i in self.economy_repository.trade_items(country.id, direction)],
            partners=[TradePartnerOut.model_validate(p) for p in self.economy_repository.trade_partners(country.id, direction)],
        )
