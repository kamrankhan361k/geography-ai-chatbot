#!/usr/bin/env python
"""Phase 2 seed ingestion pipeline (assignment section 39).

Raw JSON -> parse -> normalize -> validate -> load -> quality report.

Usage (from repository root):
    PYTHONPATH=backend python scripts/ingest/ingest_countries.py \
        --data data/processed/countries_seed.json [--database-url sqlite:///./geography.db]

The pipeline is repeatable: re-running upserts by ISO alpha-3 code.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.models import (  # noqa: E402
    AdministrativeRegion, Border, Climate, Country, CountryLanguage, Lake,
    Language, Mountain, Population, River, Source,
)
from app.validators.rules import validate_country_record  # noqa: E402


def load_sources(db, dataset: dict) -> dict:
    by_name: dict = {}
    for s in dataset.get("sources", []):
        existing = db.execute(select(Source).where(Source.name == s["name"])).scalars().first()
        if existing:
            by_name[s["name"]] = existing
            continue
        src = Source(name=s["name"], url=s.get("url"), tier=s.get("tier", "reference dataset"))
        db.add(src)
        db.flush()
        by_name[s["name"]] = src
    return by_name


def ingest_country(db, record: dict, sources: dict) -> list:
    """Load one country record. Returns list of validation/ingestion errors."""
    errors = validate_country_record(record)
    if errors:
        return errors

    src_name = record.get("geo_source")
    src = sources.get(src_name) if src_name else None

    country = db.execute(
        select(Country).where(Country.iso_alpha3 == record["iso_alpha3"])
    ).scalars().first()

    fields = {
        "name": record["name"], "official_name": record.get("official_name"),
        "iso_alpha2": record.get("iso_alpha2"), "iso_alpha3": record["iso_alpha3"],
        "numeric_code": record.get("numeric_code"), "capital": record.get("capital"),
        "continent": record.get("continent"), "region": record.get("region"),
        "subregion": record.get("subregion"), "latitude": record.get("latitude"),
        "longitude": record.get("longitude"), "timezones": record.get("timezones"),
        "internet_domain": record.get("internet_domain"), "calling_code": record.get("calling_code"),
        "flag_url": record.get("flag_url"), "area_km2": record.get("area_km2"),
        "land_area_km2": record.get("land_area_km2"), "water_area_km2": record.get("water_area_km2"),
        "coastline_km": record.get("coastline_km"),
        "highest_elevation_m": record.get("highest_elevation_m"),
        "lowest_elevation_m": record.get("lowest_elevation_m"),
        "landlocked": bool(record.get("landlocked", False)),
        "equator_crossed": bool(record.get("equator_crossed", False)),
        "geo_source_id": src.id if src else None,
        "geo_reference_year": record.get("geo_reference_year"),
    }
    if country is None:
        country = Country(**fields)
        db.add(country)
    else:
        for k, v in fields.items():
            setattr(country, k, v)
    db.flush()

    def replace_children(model, rows, map_fields):
        for old in db.execute(select(model).where(model.country_id == country.id)).scalars():
            db.delete(old)
        for row in rows or []:
            db.add(model(country_id=country.id, **{k: row.get(k) for k in map_fields}))

    replace_children(Mountain, record.get("mountains"), ["name", "elevation_m", "mountain_range", "is_highest"])
    replace_children(River, record.get("rivers"), ["name", "length_km", "note"])
    replace_children(Lake, record.get("lakes"), ["name", "area_km2", "note"])
    replace_children(AdministrativeRegion, record.get("regions"), ["name", "region_type", "capital"])

    pop = record.get("population")
    if pop:
        pop_src = sources.get(pop.get("source")) if pop.get("source") else None
        existing = db.execute(
            select(Population).where(
                Population.country_id == country.id, Population.year == pop["year"]
            )
        ).scalars().first()
        pop_fields = {
            "country_id": country.id, "year": pop["year"], "total": pop["total"],
            "density": pop.get("density"), "growth_rate": pop.get("growth_rate"),
            "birth_rate": pop.get("birth_rate"), "death_rate": pop.get("death_rate"),
            "fertility_rate": pop.get("fertility_rate"), "median_age": pop.get("median_age"),
            "life_expectancy": pop.get("life_expectancy"),
            "male_life_expectancy": pop.get("male_life_expectancy"),
            "female_life_expectancy": pop.get("female_life_expectancy"),
            "urban_pct": pop.get("urban_pct"), "rural_pct": pop.get("rural_pct"),
            "literacy_rate": pop.get("literacy_rate"), "male_literacy": pop.get("male_literacy"),
            "female_literacy": pop.get("female_literacy"), "largest_city": pop.get("largest_city"),
            "source_id": pop_src.id if pop_src else None,
        }
        if existing:
            for k, v in pop_fields.items():
                setattr(existing, k, v)
        else:
            db.add(Population(**pop_fields))

    for old in db.execute(
        select(CountryLanguage).where(CountryLanguage.country_id == country.id)
    ).scalars():
        db.delete(old)
    for lang in record.get("languages", []):
        language = db.execute(
            select(Language).where(Language.name == lang["name"])
        ).scalars().first()
        if language is None:
            language = Language(name=lang["name"])
            db.add(language)
            db.flush()
        db.add(CountryLanguage(
            country_id=country.id, language_id=language.id,
            category=lang.get("category", "other"),
            percent_speakers=lang.get("percent_speakers"),
        ))

    cl = record.get("climate")
    if cl:
        cl_src = sources.get(cl.get("source")) if cl.get("source") else None
        existing = db.execute(
            select(Climate).where(Climate.country_id == country.id)
        ).scalars().first()
        cl_fields = {
            "country_id": country.id, "classification": cl.get("classification"),
            "avg_annual_temp_c": cl.get("avg_annual_temp_c"),
            "avg_summer_temp_c": cl.get("avg_summer_temp_c"),
            "avg_winter_temp_c": cl.get("avg_winter_temp_c"),
            "avg_annual_rainfall_mm": cl.get("avg_annual_rainfall_mm"),
            "rainy_season": cl.get("rainy_season"), "dry_season": cl.get("dry_season"),
            "hottest_region": cl.get("hottest_region"), "coldest_region": cl.get("coldest_region"),
            "wettest_region": cl.get("wettest_region"), "driest_region": cl.get("driest_region"),
            "snowfall": cl.get("snowfall"), "natural_hazards": cl.get("natural_hazards"),
            "source_id": cl_src.id if cl_src else None,
            "reference_year": cl.get("reference_year"), "notes": cl.get("notes"),
        }
        if existing:
            for k, v in cl_fields.items():
                setattr(existing, k, v)
        else:
            db.add(Climate(**cl_fields))
    return []


def ingest_borders(db, dataset: dict) -> list:
    errors: list = []
    for b in dataset.get("borders", []):
        c1 = db.execute(select(Country).where(Country.name == b["country"])).scalars().first()
        c2 = db.execute(select(Country).where(Country.name == b["neighbor"])).scalars().first()
        if not c1 or not c2:
            errors.append(f"Border skipped, unknown country: {b}")
            continue
        for a_id, b_id in ((c1.id, c2.id), (c2.id, c1.id)):
            existing = db.execute(
                select(Border).where(
                    Border.country_id == a_id, Border.neighbor_id == b_id
                )
            ).scalars().first()
            if existing:
                existing.border_length_km = b.get("border_length_km")
                existing.note = b.get("note")
            else:
                db.add(Border(
                    country_id=a_id, neighbor_id=b_id,
                    border_length_km=b.get("border_length_km"), note=b.get("note"),
                ))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest country seed dataset")
    parser.add_argument("--data", default="data/processed/countries_seed.json")
    parser.add_argument("--database-url", default=None)
    args = parser.parse_args()

    database_url = args.database_url or "sqlite:///./geography.db"
    engine = create_engine(database_url)
    from app.database.session import Base
    import app.models  # noqa: F401
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    dataset = json.loads(Path(args.data).read_text(encoding="utf-8"))
    stats = {"ingested": 0, "failed": 0}
    all_errors: list = []

    with Session() as db:
        sources = load_sources(db, dataset)
        for record in dataset["countries"]:
            errors = ingest_country(db, record, sources)
            if errors:
                stats["failed"] += 1
                all_errors += [f"{record.get('name')}: {e}" for e in errors]
            else:
                stats["ingested"] += 1
        all_errors += ingest_borders(db, dataset)
        db.commit()

    print(json.dumps(stats, indent=2))
    if all_errors:
        print("VALIDATION ERRORS:", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print("Quality check: all records valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
