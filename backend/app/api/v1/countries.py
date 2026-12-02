from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.country import CountryRepository
from app.services.climate_service import ClimateService
from app.services.country_service import CountryService
from app.services.population_service import PopulationService

router = APIRouter(prefix="/countries", tags=["countries"])


def _source(source):
    if source is None:
        return None
    return {"name": source.name, "url": getattr(source, "url", None)}


@router.get("")
def list_countries(region: str | None = Query(default=None), db: Session = Depends(get_db)):
    countries = CountryRepository(db).list(region=region)
    return [
        {
            "id": c.id,
            "name": c.name,
            "official_name": c.official_name,
            "iso_alpha2": c.iso_alpha2,
            "iso_alpha3": c.iso_alpha3,
            "capital": c.capital,
            "continent": c.continent,
            "region": c.region,
            "subregion": c.subregion,
            "area_km2": c.area_km2,
        }
        for c in countries
    ]


@router.get("/search")
def search_countries(q: str = Query(min_length=1), db: Session = Depends(get_db)):
    return [
        {"id": c.id, "name": c.name, "capital": c.capital,
         "iso_alpha2": c.iso_alpha2, "iso_alpha3": c.iso_alpha3}
        for c in CountryRepository(db).search(q)
    ]


@router.get("/{identifier}/geography")
def country_geography(identifier: str, db: Session = Depends(get_db)):
    g = CountryService(db).geography(identifier)
    return {
        "country": g.country,
        "area_km2": g.area_km2,
        "land_area_km2": g.land_area_km2,
        "coastline_km": g.coastline_km,
        "geo_reference_year": g.geo_reference_year,
        "source": _source(g.source),
        "neighbors": [
            {"name": n.name, "iso_alpha2": n.iso_alpha2,
             "iso_alpha3": n.iso_alpha3, "border_length_km": n.border_length_km}
            for n in g.neighbors
        ],
    }


@router.get("/{identifier}/neighbors")
def country_neighbors(identifier: str, db: Session = Depends(get_db)):
    country = CountryRepository(db).get_by_identifier(identifier)
    return [
        {"name": b.neighbor.name, "iso_alpha2": b.neighbor.iso_alpha2,
         "iso_alpha3": b.neighbor.iso_alpha3, "border_length_km": b.border_length_km}
        for b in CountryRepository(db).neighbors(country)
    ]


@router.get("/{identifier}/population")
def country_population(identifier: str, db: Session = Depends(get_db)):
    p = PopulationService(db).latest(identifier)
    return {
        "country": p.country, "year": p.year or None, "total": p.total,
        "density": p.density, "life_expectancy": p.life_expectancy,
        "literacy_rate": p.literacy_rate, "urban_pct": p.urban_pct,
        "source": _source(p.source),
    }


@router.get("/{identifier}/climate")
def country_climate(identifier: str, db: Session = Depends(get_db)):
    c = ClimateService(db).climate(identifier)
    return {
        "country": c.country, "classification": c.classification,
        "avg_annual_temp_c": c.avg_annual_temp_c,
        "avg_annual_rainfall_mm": c.avg_annual_rainfall_mm,
        "rainy_season": c.rainy_season, "dry_season": c.dry_season,
        "natural_hazards": c.natural_hazards,
        "reference_year": c.reference_year, "source": _source(c.source),
        "notes": c.notes,
    }


@router.get("/{identifier}")
def get_country(identifier: str, db: Session = Depends(get_db)):
    c = CountryService(db).detail(identifier)
    return {
        "id": c.id,
        "name": c.name,
        "official_name": c.official_name,
        "iso_alpha2": c.iso_alpha2,
        "iso_alpha3": c.iso_alpha3,
        "capital": c.capital,
        "continent": c.continent,
        "region": c.region,
        "subregion": c.subregion,
        "area_km2": c.area_km2,
        "land_area_km2": c.land_area_km2,
        "coastline_km": c.coastline_km,
        "highest_elevation_m": c.highest_elevation_m,
        "landlocked": c.landlocked,
        "geo_reference_year": c.geo_reference_year,
        "source": _source(c.source),
    }
