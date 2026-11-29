from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.people import Person


class PeopleRepository:
    def __init__(self, db: Session):
        self.db = db

    def people(self, country_id: int, category: str | None = None) -> list[Person]:
        stmt = select(Person).where(Person.country_id == country_id).order_by(Person.name)
        if category:
            stmt = stmt.where(Person.category == category)
        return list(self.db.execute(stmt).scalars().all())
