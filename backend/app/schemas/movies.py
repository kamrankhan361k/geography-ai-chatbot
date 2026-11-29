from pydantic import BaseModel, ConfigDict

from app.schemas.country import SourceRef


class MovieOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    release_year: int | None = None
    genre: str | None = None
    director: str | None = None
    actors: list[str] | None = None
    description: str | None = None
    awards: list[str] | None = None
    rating: str | None = None


class TvShowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    years: str | None = None
    genre: str | None = None
    description: str | None = None


class FilmIndustryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    hub_city: str | None = None
    description: str | None = None
