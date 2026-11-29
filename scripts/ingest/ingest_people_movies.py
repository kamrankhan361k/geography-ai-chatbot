#!/usr/bin/env python
"""Phase 5 ingestion: famous people, movies, TV shows, film industries.

Usage (from repository root, after ingest_countries.py):
    PYTHONPATH=backend python scripts/ingest/ingest_people_movies.py \
        --data data/processed/people_movies_seed.json [--database-url sqlite:///./geography.db]

Repeatable: re-running replaces child records per country.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.models import (  # noqa: E402
    Country, FilmIndustry, Movie, Person, TvShow,
)

PERSON_FIELDS = [
    "name", "profession", "category", "birth_date", "death_date",
    "short_bio", "achievements", "known_for", "photo_url",
]
MOVIE_FIELDS = [
    "title", "release_year", "genre", "director", "actors",
    "description", "awards", "rating",
]
TV_FIELDS = ["title", "years", "genre", "description"]
INDUSTRY_FIELDS = ["name", "hub_city", "description"]


def ingest(db, dataset: dict) -> list:
    errors = []
    for name, data in sorted(dataset.get("countries", {}).items()):
        country = db.execute(select(Country).where(Country.name == name)).scalars().first()
        if country is None:
            errors.append(f"Unknown country '{name}' - run ingest_countries.py first")
            continue

        for model, key, fields in (
            (Person, "people", PERSON_FIELDS),
            (Movie, "movies", MOVIE_FIELDS),
            (TvShow, "tv_shows", TV_FIELDS),
        ):
            for old in db.execute(select(model).where(model.country_id == country.id)).scalars():
                db.delete(old)
            for row in data.get(key, []):
                db.add(model(country_id=country.id, **{k: row.get(k) for k in fields}))

        industry = data.get("film_industry")
        if industry:
            existing = db.execute(
                select(FilmIndustry).where(FilmIndustry.country_id == country.id)
            ).scalars().first()
            fields = {k: industry.get(k) for k in INDUSTRY_FIELDS}
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(FilmIndustry(country_id=country.id, **fields))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest people and movies seed dataset")
    parser.add_argument("--data", default="data/processed/people_movies_seed.json")
    parser.add_argument("--database-url", default=None)
    args = parser.parse_args()

    database_url = args.database_url or "sqlite:///./geography.db"
    engine = create_engine(database_url)
    from app.database.session import Base
    import app.models  # noqa: F401
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    dataset = json.loads(Path(args.data).read_text(encoding="utf-8"))
    with Session() as db:
        errors = ingest(db, dataset)
        db.commit()

    if errors:
        print("INGESTION ERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print("People and movies ingestion complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
