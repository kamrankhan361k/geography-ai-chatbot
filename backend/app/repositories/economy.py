from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.economy import Currency, Economy, TradeItem, TradePartner


class EconomyRepository:
    def __init__(self, db: Session):
        self.db = db

    def latest_economy(self, country_id: int) -> Economy | None:
        stmt = (
            select(Economy)
            .where(Economy.country_id == country_id)
            .options(joinedload(Economy.source))
            .order_by(Economy.year.desc())
        )
        return self.db.execute(stmt).scalars().first()

    def currency(self, country_id: int) -> Currency | None:
        stmt = (
            select(Currency)
            .where(Currency.country_id == country_id)
            .options(joinedload(Currency.source))
        )
        return self.db.execute(stmt).scalars().first()

    def trade_items(self, country_id: int, direction: str | None = None) -> list[TradeItem]:
        stmt = (
            select(TradeItem)
            .where(TradeItem.country_id == country_id)
            .order_by(TradeItem.share_pct.desc().nullslast(), TradeItem.name)
        )
        if direction:
            stmt = stmt.where(TradeItem.direction == direction)
        return list(self.db.execute(stmt).scalars().all())

    def trade_partners(self, country_id: int, direction: str | None = None) -> list[TradePartner]:
        stmt = (
            select(TradePartner)
            .where(TradePartner.country_id == country_id)
            .order_by(TradePartner.share_pct.desc().nullslast(), TradePartner.partner_name)
        )
        if direction:
            stmt = stmt.where(TradePartner.direction == direction)
        return list(self.db.execute(stmt).scalars().all())
