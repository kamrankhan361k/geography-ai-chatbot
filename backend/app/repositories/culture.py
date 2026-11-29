from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.culture import Festival, Food, Landmark, Tradition


class CultureRepository:
    def __init__(self, db: Session):
        self.db = db

    def foods(
        self, country_id: int, category: str | None = None, limit: int | None = None
    ) -> list[Food]:
        stmt = (
            select(Food)
            .where(Food.country_id == country_id)
            .order_by(Food.popularity.desc().nullslast(), Food.name)
        )
        if category:
            stmt = stmt.where(Food.category == category)
        if limit:
            stmt = stmt.limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def festivals(self, country_id: int) -> list[Festival]:
        stmt = select(Festival).where(Festival.country_id == country_id).order_by(Festival.name)
        return list(self.db.execute(stmt).scalars().all())

    def traditions(self, country_id: int) -> list[Tradition]:
        stmt = select(Tradition).where(Tradition.country_id == country_id).order_by(Tradition.name)
        return list(self.db.execute(stmt).scalars().all())

    def landmarks(
        self, country_id: int, landmark_type: str | None = None, unesco_only: bool = False
    ) -> list[Landmark]:
        stmt = select(Landmark).where(Landmark.country_id == country_id).order_by(Landmark.name)
        if landmark_type:
            stmt = stmt.where(Landmark.landmark_type == landmark_type)
        if unesco_only:
            stmt = stmt.where(Landmark.unesco == 1)
        return list(self.db.execute(stmt).scalars().all())
