from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    official_name: Mapped[str | None] = mapped_column(String(200))
    iso_alpha2: Mapped[str | None] = mapped_column(String(2), unique=True)
    iso_alpha3: Mapped[str | None] = mapped_column(String(3), unique=True)
    numeric_code: Mapped[str | None] = mapped_column(String(3))
    capital: Mapped[str | None] = mapped_column(String(100))
    continent: Mapped[str | None] = mapped_column(String(50))
    region: Mapped[str | None] = mapped_column(String(100))
    subregion: Mapped[str | None] = mapped_column(String(100))
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    timezones: Mapped[list | None] = mapped_column(JSON)
    internet_domain: Mapped[str | None] = mapped_column(String(10))
    calling_code: Mapped[str | None] = mapped_column(String(10))
    flag_url: Mapped[str | None] = mapped_column(String(500))
    area_km2: Mapped[float | None] = mapped_column(Float)
    land_area_km2: Mapped[float | None] = mapped_column(Float)
    water_area_km2: Mapped[float | None] = mapped_column(Float)
    coastline_km: Mapped[float | None] = mapped_column(Float)
    highest_elevation_m: Mapped[float | None] = mapped_column(Float)
    lowest_elevation_m: Mapped[float | None] = mapped_column(Float)
    landlocked: Mapped[bool] = mapped_column(Boolean, default=False)
    equator_crossed: Mapped[bool] = mapped_column(Boolean, default=False)
    geo_source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id"))
    geo_reference_year: Mapped[int | None] = mapped_column(Integer)
    geo_retrieved_at: Mapped[DateTime | None] = mapped_column(DateTime)

    geo_source = relationship("Source", foreign_keys=[geo_source_id])
    borders = relationship("Border", foreign_keys="Border.country_id", back_populates="country")
    populations = relationship("Population", back_populates="country")
    cities = relationship("City", back_populates="country")
    languages = relationship("CountryLanguage", back_populates="country")
    climates = relationship("Climate", back_populates="country", uselist=False)
    mountains = relationship("Mountain", back_populates="country")
    rivers = relationship("River", back_populates="country")
    lakes = relationship("Lake", back_populates="country")
    regions = relationship("AdministrativeRegion", back_populates="country")


class Border(Base):
    __tablename__ = "country_borders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    neighbor_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    border_length_km: Mapped[float | None] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(300))

    country = relationship("Country", foreign_keys=[country_id], back_populates="borders")
    neighbor = relationship("Country", foreign_keys=[neighbor_id])


class AdministrativeRegion(Base):
    __tablename__ = "country_regions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    region_type: Mapped[str] = mapped_column(String(50), nullable=False, default="province")
    capital: Mapped[str | None] = mapped_column(String(120))
    country = relationship("Country", back_populates="regions")


class Mountain(Base):
    __tablename__ = "country_mountains"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    elevation_m: Mapped[float | None] = mapped_column(Float)
    mountain_range: Mapped[str | None] = mapped_column(String(150))
    is_highest: Mapped[bool] = mapped_column(Boolean, default=False)
    country = relationship("Country", back_populates="mountains")


class River(Base):
    __tablename__ = "country_rivers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    length_km: Mapped[float | None] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(300))
    country = relationship("Country", back_populates="rivers")


class Lake(Base):
    __tablename__ = "country_lakes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    area_km2: Mapped[float | None] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(300))
    country = relationship("Country", back_populates="lakes")
