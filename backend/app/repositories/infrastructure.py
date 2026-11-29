from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.infrastructure import (
    Airport, InternetStat, Port, Railway, Road, University,
)


class InfrastructureRepository:
    def __init__(self, db: Session):
        self.db = db

    def airports(self, country_id: int, international_only: bool = False) -> list[Airport]:
        stmt = select(Airport).where(Airport.country_id == country_id).order_by(Airport.name)
        if international_only:
            stmt = stmt.where(Airport.is_international == 1)
        return list(self.db.execute(stmt).scalars().all())

    def railways(self, country_id: int) -> Railway | None:
        stmt = (
            select(Railway)
            .where(Railway.country_id == country_id)
            .options(joinedload(Railway.source))
        )
        return self.db.execute(stmt).scalars().first()

    def roads(self, country_id: int) -> Road | None:
        stmt = (
            select(Road).where(Road.country_id == country_id).options(joinedload(Road.source))
        )
        return self.db.execute(stmt).scalars().first()

    def ports(self, country_id: int) -> list[Port]:
        stmt = select(Port).where(Port.country_id == country_id).order_by(Port.name)
        return list(self.db.execute(stmt).scalars().all())

    def universities(
        self,
        country_id: int,
        public_only: bool = False,
        major_only: bool = False,
    ) -> list[University]:
        stmt = (
            select(University).where(University.country_id == country_id).order_by(University.name)
        )
        if public_only:
            stmt = stmt.where(University.public_private == "public")
        if major_only:
            stmt = stmt.where(University.is_major == 1)
        return list(self.db.execute(stmt).scalars().all())

    def latest_internet(self, country_id: int) -> InternetStat | None:
        stmt = (
            select(InternetStat)
            .where(InternetStat.country_id == country_id)
            .options(joinedload(InternetStat.source))
            .order_by(InternetStat.year.desc())
        )
        return self.db.execute(stmt).scalars().first()
