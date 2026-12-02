from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Population(Base):
    __tablename__ = "populations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    total: Mapped[float] = mapped_column(Float, nullable=False)
    density: Mapped[float | None] = mapped_column(Float)
    growth_rate: Mapped[float | None] = mapped_column(Float)
    birth_rate: Mapped[float | None] = mapped_column(Float)
    death_rate: Mapped[float | None] = mapped_column(Float)
    fertility_rate: Mapped[float | None] = mapped_column(Float)
    median_age: Mapped[float | None] = mapped_column(Float)
    life_expectancy: Mapped[float | None] = mapped_column(Float)
    male_life_expectancy: Mapped[float | None] = mapped_column(Float)
    female_life_expectancy: Mapped[float | None] = mapped_column(Float)
    urban_pct: Mapped[float | None] = mapped_column(Float)
    rural_pct: Mapped[float | None] = mapped_column(Float)
    literacy_rate: Mapped[float | None] = mapped_column(Float)
    male_literacy: Mapped[float | None] = mapped_column(Float)
    female_literacy: Mapped[float | None] = mapped_column(Float)
    largest_city: Mapped[str | None] = mapped_column(String(120))
    source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id"))
    source_url: Mapped[str | None] = mapped_column(String(500))

    country = relationship("Country", back_populates="populations")
    source = relationship("Source", foreign_keys=[source_id])


class City(Base):
    __tablename__ = "cities"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    population: Mapped[float | None] = mapped_column(Float)
    year: Mapped[int | None] = mapped_column(Integer)
    is_largest: Mapped[int] = mapped_column(Integer, default=0)
    country = relationship("Country", back_populates="cities")


class Language(Base):
    __tablename__ = "languages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)


class CountryLanguage(Base):
    __tablename__ = "country_languages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    language_id: Mapped[int] = mapped_column(ForeignKey("languages.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False, default="other")
    percent_speakers: Mapped[float | None] = mapped_column(Float)
    country = relationship("Country", back_populates="languages")
    language = relationship("Language")
