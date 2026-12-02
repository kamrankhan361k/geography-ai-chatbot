from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from app.repositories.country import CountryRepository


@dataclass
class SourceOut:
    name: str
    url: str | None = None


@dataclass
class CountryDetail:
    id: int
    name: str
    official_name: str | None
    iso_alpha2: str | None
    iso_alpha3: str | None
    capital: str | None
    continent: str | None
    region: str | None
    subregion: str | None
    area_km2: float | None
    land_area_km2: float | None
    coastline_km: float | None
    highest_elevation_m: float | None
    landlocked: bool
    geo_reference_year: int | None
    source: Any


@dataclass
class NeighborOut:
    name: str
    iso_alpha2: str | None
    iso_alpha3: str | None
    border_length_km: float | None


@dataclass
class GeographyOut:
    country: str
    area_km2: float | None
    land_area_km2: float | None
    coastline_km: float | None
    geo_reference_year: int | None
    source: Any
    neighbors: list
    mountains: list
    rivers: list
    regions: list


class CountryService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CountryRepository(db)

    def detail(self, identifier: str) -> CountryDetail:
        c = self.repo.get_by_identifier(identifier)
        source = c.geo_source
        source_out = SourceOut(name=source.name, url=source.url) if source else None
        return CountryDetail(
            id=c.id, name=c.name, official_name=c.official_name or c.name,
            iso_alpha2=c.iso_alpha2, iso_alpha3=c.iso_alpha3, capital=c.capital,
            continent=c.continent, region=c.region, subregion=c.subregion,
            area_km2=c.area_km2, land_area_km2=c.land_area_km2,
            coastline_km=c.coastline_km, highest_elevation_m=c.highest_elevation_m,
            landlocked=bool(c.landlocked), geo_reference_year=c.geo_reference_year,
            source=source_out,
        )

    def geography(self, identifier: str) -> GeographyOut:
        c = self.repo.get_by_identifier(identifier)
        source = c.geo_source
        source_out = SourceOut(name=source.name, url=source.url) if source else None
        neighbors = [
            NeighborOut(
                name=b.neighbor.name,
                iso_alpha2=b.neighbor.iso_alpha2,
                iso_alpha3=b.neighbor.iso_alpha3,
                border_length_km=b.border_length_km,
            )
            for b in self.repo.neighbors(c)
        ]
        return GeographyOut(
            country=c.name, area_km2=c.area_km2, land_area_km2=c.land_area_km2,
            coastline_km=c.coastline_km, geo_reference_year=c.geo_reference_year,
            source=source_out, neighbors=neighbors,
            mountains=c.mountains, rivers=c.rivers, regions=c.regions,
        )
