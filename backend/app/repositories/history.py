from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.history import HistoricalEvent, HistoricalPeriod, Independence


class HistoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def independence(self, country_id: int) -> Independence | None:
        stmt = (
            select(Independence)
            .where(Independence.country_id == country_id)
            .options(joinedload(Independence.source))
        )
        return self.db.execute(stmt).scalars().first()

    def periods(self, country_id: int) -> list[HistoricalPeriod]:
        stmt = (
            select(HistoricalPeriod)
            .where(HistoricalPeriod.country_id == country_id)
            .order_by(HistoricalPeriod.start_year)
        )
        return list(self.db.execute(stmt).scalars().all())

    def events(self, country_id: int) -> list[HistoricalEvent]:
        stmt = (
            select(HistoricalEvent)
            .where(HistoricalEvent.country_id == country_id)
            .order_by(HistoricalEvent.sort_year)
        )
        return list(self.db.execute(stmt).scalars().all())
