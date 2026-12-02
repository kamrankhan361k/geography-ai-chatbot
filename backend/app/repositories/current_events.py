from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.current_events import CurrentEvent


class CurrentEventsRepository:
    def __init__(self, db: Session):
        self.db = db

    def latest(
        self,
        country_id: int,
        category: str | None = None,
        limit: int = 10,
    ) -> list[CurrentEvent]:
        stmt = (
            select(CurrentEvent)
            .where(CurrentEvent.country_id == country_id)
            .order_by(CurrentEvent.event_date.desc())
            .limit(limit)
        )
        if category:
            stmt = stmt.where(CurrentEvent.category == category)
        return list(self.db.execute(stmt).scalars().all())
