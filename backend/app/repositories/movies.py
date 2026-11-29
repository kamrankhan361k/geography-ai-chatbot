from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.movies import FilmIndustry, Movie, TvShow


class MoviesRepository:
    def __init__(self, db: Session):
        self.db = db

    def movies(self, country_id: int) -> list[Movie]:
        stmt = select(Movie).where(Movie.country_id == country_id).order_by(Movie.release_year)
        return list(self.db.execute(stmt).scalars().all())

    def tv_shows(self, country_id: int) -> list[TvShow]:
        stmt = select(TvShow).where(TvShow.country_id == country_id).order_by(TvShow.title)
        return list(self.db.execute(stmt).scalars().all())

    def film_industry(self, country_id: int) -> FilmIndustry | None:
        stmt = select(FilmIndustry).where(FilmIndustry.country_id == country_id)
        return self.db.execute(stmt).scalars().first()
