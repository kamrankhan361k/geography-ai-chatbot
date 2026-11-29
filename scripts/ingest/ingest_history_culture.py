#!/usr/bin/env python
"""Phase 3 ingestion: history and culture records (independence, periods,
events, foods, festivals, traditions, landmarks).

Usage (from repository root, after running ingest_countries.py):
    PYTHONPATH=backend python scripts/ingest/ingest_history_culture.py \
        --data data/processed/history_culture_seed.json [--database-url sqlite:///./geography.db]

Repeatable: re-running replaces child records (foods, events, ...) per country.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.models import (  # noqa: E402
    Country, Festival, Food, HistoricalEvent, HistoricalPeriod, Independence,
    Landmark, Source, Tradition,
)

MODEL_MAP = {
    "periods": (HistoricalPeriod, ["name", "start_year", "end_year", "description"]),
    "events": (HistoricalEvent, ["sort_year", "year_label", "event_date", "title", "description", "category"]),
    "foods": (Food, ["name", "description", "category", "region", "popularity"]),
    "festivals": (Festival, ["name", "festival_type", "date_or_season", "description"]),
    "traditions": (Tradition, ["name", "category", "description"]),
    "landmarks": (Landmark, ["name", "landmark_type", "location", "description", "unesco", "year_built"]),
}


def load_sources(db, dataset: dict) -> dict:
    by_name = {}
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


def replace_children(db, country_id: int, section: str, rows: list) -> None:
    model, fields = MODEL_MAP[section]
    for old in db.execute(select(model).where(model.country_id == country_id)).scalars():
        db.delete(old)
    for row in rows or []:
        db.add(model(country_id=country_id, **{k: row.get(k) for k in fields}))


def ingest(db, dataset: dict) -> list:
    errors = []
    sources = load_sources(db, dataset)
    history = dataset.get("history", {})
    culture = dataset.get("culture", {})

    for name in sorted(set(history) | set(culture)):
        country = db.execute(select(Country).where(Country.name == name)).scalars().first()
        if country is None:
            errors.append(f"Unknown country '{name}' - run ingest_countries.py first")
            continue

        h = history.get(name, {})
        indep = h.get("independence")
        if indep:
            src = sources.get(indep.get("source")) if indep.get("source") else None
            existing = db.execute(
                select(Independence).where(Independence.country_id == country.id)
            ).scalars().first()
            fields = {
                "country_id": country.id,
                "independence_year": indep.get("independence_year"),
                "independence_date": indep.get("independence_date"),
                "independence_from": indep.get("independence_from"),
                "national_day": indep.get("national_day"),
                "national_day_date": indep.get("national_day_date"),
                "colonial_history": indep.get("colonial_history"),
                "notes": indep.get("notes"),
                "source_id": src.id if src else None,
                "reference_year": indep.get("reference_year"),
            }
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(Independence(**fields))

        replace_children(db, country.id, "periods", h.get("periods"))
        replace_children(db, country.id, "events", h.get("events"))

        c = culture.get(name, {})
        replace_children(db, country.id, "foods", c.get("foods"))
        replace_children(db, country.id, "festivals", c.get("festivals"))
        replace_children(db, country.id, "traditions", c.get("traditions"))
        replace_children(db, country.id, "landmarks", c.get("landmarks"))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest history and culture seed dataset")
    parser.add_argument("--data", default="data/processed/history_culture_seed.json")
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
    print("History and culture ingestion complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
