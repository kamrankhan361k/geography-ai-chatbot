from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository
from app.repositories.movies import MoviesRepository
from app.schemas.movies import FilmIndustryOut, MovieOut, TvShowOut


class MovieService:
    def __init__(self, db: Session):
        self.countries = CountryRepository(db)
        self.movies_repository = MoviesRepository(db)

    def movies(self, identifier: str) -> list[MovieOut]:
        country = self.countries.get_by_identifier(identifier)
        return [MovieOut.model_validate(m) for m in self.movies_repository.movies(country.id)]

    def tv_shows(self, identifier: str) -> list[TvShowOut]:
        country = self.countries.get_by_identifier(identifier)
        return [TvShowOut.model_validate(t) for t in self.movies_repository.tv_shows(country.id)]

    def film_industry(self, identifier: str) -> FilmIndustryOut | None:
        country = self.countries.get_by_identifier(identifier)
        industry = self.movies_repository.film_industry(country.id)
        if industry is None:
            return None
        return FilmIndustryOut.model_validate(industry)
