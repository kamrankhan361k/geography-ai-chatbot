#!/usr/bin/env python
"""Phase 8 ingestion: current events (assignment section 19).

Loads dated, sourced events into the `current_events` table. Events are
de-duplicated by (country, title, event_date).

PRODUCTION TODO: implement a live adapter fetching from news APIs / RSS
(Reuters, AP, national agencies) with API keys from environment variables.
This seed loader demonstrates and validates the pipeline offline.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.models import Country, CurrentEvent  # noqa: E402


def ingest(db, dataset: dict) -> list:
    errors = []
    today = datetime.now(timezone.utc).date().isoformat()
    for e in dataset.get("events", []):
        # hard validation: sourced, dated, described (sections 19, 45)
        missing = [k for k in ("title", "source_name", "retrieved_date") if not e.get(k)]
        if missing:
            errors.append(f"Event rejected, missing {missing}: {e.get('title', '?')}")
            continue
        country = db.execute(select(Country).where(Country.name == e["country"])).scalars().first()
        if country is None:
            errors.append(f"Unknown country '{e.get('country')}' - run ingest_countries.py first")
            continue
        existing = db.execute(
            select(CurrentEvent).where(
                CurrentEvent.country_id == country.id,
                CurrentEvent.title == e["title"],
                CurrentEvent.event_date == e.get("event_date"),
            )
        ).scalars().first()
        if existing:
            continue  # de-duplicated
        db.add(CurrentEvent(
            country_id=country.id,
            title=e["title"],
            event_date=e.get("event_date"),
            published_date=e.get("published_date"),
            category=e.get("category"),
            description=e.get("description"),
            source_name=e["source_name"],
            source_url=e.get("source_url"),
            retrieved_date=e.get("retrieved_date", today),
            reliability=e.get("reliability", "established news organization"),
        ))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest current events dataset")
    parser.add_argument("--data", default="data/processed/current_events_seed.json")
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
    print("Current events ingestion complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
