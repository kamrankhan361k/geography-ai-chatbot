#!/usr/bin/env python
"""Phase 4 ingestion: economies, currencies, trade, airports, railways,
roads, ports, universities, internet statistics.

Usage (from repository root, after ingest_countries.py):
    PYTHONPATH=backend python scripts/ingest/ingest_economy_infrastructure.py \
        --data data/processed/economy_infrastructure_seed.json [--database-url sqlite:///./geography.db]

Repeatable: re-running replaces child records per country.
Rule enforced here: an exchange_rate is only valid with exchange_rate_date.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.models import (  # noqa: E402
    Airport, Country, Currency, Economy, InternetStat, Port, Railway, Road,
    Source, TradeItem, TradePartner, University,
)

ECONOMY_FIELDS = [
    "year", "gdp_usd", "gdp_per_capita_usd", "gdp_ppp_usd", "gdp_ppp_per_capita",
    "gdp_growth_pct", "inflation_pct", "unemployment_pct",
    "services_pct", "industry_pct", "agriculture_pct",
    "main_industries", "natural_resources", "notes",
]
CURRENCY_FIELDS = [
    "name", "code", "symbol", "central_bank", "exchange_rate",
    "exchange_rate_date", "historical_note", "notes",
]
NETWORK_FIELDS = ["total_length_km", "high_speed_km", "main_systems", "metro_systems", "note", "reference_year"]
ROAD_FIELDS = ["total_length_km", "note", "reference_year"]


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


def ingest(db, dataset: dict) -> list:
    errors = []
    sources = load_sources(db, dataset)

    for name, data in sorted(dataset.get("countries", {}).items()):
        country = db.execute(select(Country).where(Country.name == name)).scalars().first()
        if country is None:
            errors.append(f"Unknown country '{name}' - run ingest_countries.py first")
            continue

        econ = data.get("economy")
        if econ:
            src = sources.get(econ.get("source")) if econ.get("source") else None
            existing = db.execute(
                select(Economy).where(Economy.country_id == country.id, Economy.year == econ["year"])
            ).scalars().first()
            fields = {"country_id": country.id, **{k: econ.get(k) for k in ECONOMY_FIELDS},
                      "source_id": src.id if src else None}
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(Economy(**fields))

        cur = data.get("currency")
        if cur:
            if cur.get("exchange_rate") is not None and not cur.get("exchange_rate_date"):
                errors.append(f"{name}: exchange_rate without exchange_rate_date - rejected")
                cur = None
        if cur:
            src = sources.get(cur.get("source")) if cur.get("source") else None
            existing = db.execute(
                select(Currency).where(Currency.country_id == country.id)
            ).scalars().first()
            fields = {"country_id": country.id, **{k: cur.get(k) for k in CURRENCY_FIELDS},
                      "source_id": src.id if src else None}
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(Currency(**fields))

        for old in db.execute(select(TradeItem).where(TradeItem.country_id == country.id)).scalars():
            db.delete(old)
        for old in db.execute(select(TradePartner).where(TradePartner.country_id == country.id)).scalars():
            db.delete(old)
        for item in data.get("trade", {}).get("items", []):
            db.add(TradeItem(country_id=country.id, **item))
        for partner in data.get("trade", {}).get("partners", []):
            db.add(TradePartner(country_id=country.id, **partner))

        infra = data.get("infrastructure", {})
        for model, key, fields_list in (
            (Airport, "airports", None),
            (Port, "ports", None),
        ):
            for old in db.execute(select(model).where(model.country_id == country.id)).scalars():
                db.delete(old)
            for row in infra.get(key, []):
                db.add(model(country_id=country.id, **row))

        rail = infra.get("railways")
        if rail:
            src = sources.get(rail.get("source")) if rail.get("source") else None
            existing = db.execute(select(Railway).where(Railway.country_id == country.id)).scalars().first()
            fields = {"country_id": country.id, **{k: rail.get(k) for k in NETWORK_FIELDS},
                      "source_id": src.id if src else None}
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(Railway(**fields))

        roads = infra.get("roads")
        if roads:
            src = sources.get(roads.get("source")) if roads.get("source") else None
            existing = db.execute(select(Road).where(Road.country_id == country.id)).scalars().first()
            fields = {"country_id": country.id, **{k: roads.get(k) for k in ROAD_FIELDS},
                      "expressways_km": roads.get("expressways_km"),
                      "highways_note": roads.get("highways_note"),
                      "source_id": src.id if src else None}
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(Road(**fields))

        for old in db.execute(select(University).where(University.country_id == country.id)).scalars():
            db.delete(old)
        for uni in data.get("universities", []):
            db.add(University(country_id=country.id, **uni))

        net = data.get("internet")
        if net:
            src = sources.get(net.get("source")) if net.get("source") else None
            existing = db.execute(
                select(InternetStat).where(
                    InternetStat.country_id == country.id, InternetStat.year == net["year"]
                )
            ).scalars().first()
            fields = {
                "country_id": country.id, "year": net["year"],
                "internet_penetration_pct": net.get("internet_penetration_pct"),
                "mobile_penetration_pct": net.get("mobile_penetration_pct"),
                "internet_users": net.get("internet_users"),
                "mobile_subscriptions": net.get("mobile_subscriptions"),
                "avg_download_speed_mbps": net.get("avg_download_speed_mbps"),
                "note": net.get("note"), "source_id": src.id if src else None,
            }
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
            else:
                db.add(InternetStat(**fields))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest economy and infrastructure seed dataset")
    parser.add_argument("--data", default="data/processed/economy_infrastructure_seed.json")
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
    print("Economy and infrastructure ingestion complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
