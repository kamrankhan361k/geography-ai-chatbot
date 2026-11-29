from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.movies import FilmIndustryOut, MovieOut, TvShowOut
from app.services.movie_service import MovieService

router = APIRouter(prefix="/countries", tags=["movies"])


@router.get("/{identifier}/movies", response_model=list[MovieOut])
def get_movies(identifier: str, db: Session = Depends(get_db)) -> list[MovieOut]:
    return MovieService(db).movies(identifier)


@router.get("/{identifier}/tv-shows", response_model=list[TvShowOut])
def get_tv_shows(identifier: str, db: Session = Depends(get_db)) -> list[TvShowOut]:
    return MovieService(db).tv_shows(identifier)


@router.get("/{identifier}/film-industry", response_model=FilmIndustryOut)
def get_film_industry(identifier: str, db: Session = Depends(get_db)) -> FilmIndustryOut | None:
    return MovieService(db).film_industry(identifier)
