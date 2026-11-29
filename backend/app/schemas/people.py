from pydantic import BaseModel, ConfigDict

from app.schemas.country import SourceRef


class PersonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    profession: str | None = None
    category: str
    birth_date: str | None = None
    death_date: str | None = None
    short_bio: str | None = None
    achievements: str | None = None
    known_for: str | None = None
