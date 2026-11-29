from sqlalchemy import JSON, Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.session import Base


class Movie(Base):
    """Famous movies (assignment section 14)."""

    __tablename__ = "movies"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    title = Column(String(250), nullable=False)
    release_year = Column(Integer, index=True)
    genre = Column(String(120))
    director = Column(String(150))
    actors = Column(JSON, default=list)
    description = Column(Text)
    awards = Column(JSON, default=list)
    rating = Column(String(20))                    # only where reliable, e.g. "8.4 (IMDb)"
    source_id = Column(Integer, ForeignKey("sources.id"))


class TvShow(Base):
    __tablename__ = "tv_shows"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    title = Column(String(250), nullable=False)
    years = Column(String(30))                     # e.g. "2011-2012"
    genre = Column(String(120))
    description = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))


class FilmIndustry(Base):
    __tablename__ = "film_industries"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, unique=True)
    name = Column(String(150), nullable=False)     # e.g. "Lollywood"
    hub_city = Column(String(120))
    description = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))
