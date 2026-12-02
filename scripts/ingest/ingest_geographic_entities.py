#!/usr/bin/env python
"""Idempotently ingest the shared geographic-entity starter dataset.

Usage from the repository root:
    python scripts/ingest/ingest_geographic_entities.py
    python scripts/ingest/ingest_geographic_entities.py --database-url sqlite:///./geography.db
"""

import argparse
import json
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
backend_root = project_root / "backend"
if not backend_root.is_dir() and (project_root / "app").is_dir():
    backend_root = project_root
if not (backend_root / "app").is_dir():
    raise RuntimeError("Could not locate the backend app package.")
sys.path.insert(0, str(backend_root))

from sqlalchemy import create_engine, func, select  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.database.session import Base  # noqa: E402
from app.models import (  # noqa: E402
    AdministrativeRegion,
    Border,
    City,
    Country,
    GeographicEntity,
    GeographicEntityExternalIdentifier,
    GeographicEntityLegacyLink,
    GeographicEntityName,
    GeographicEntityRelationship,
    Lake,
    Mountain,
    River,
)
from app.validators.geographic_entity import (  # noqa: E402
    GeographicEntityType,
    GeographicNameType,
    GeographicRelationshipType,
    normalize_authority,
    normalize_geographic_name,
    normalize_language_code,
    validate_external_identifier,
)

LEGACY_MODELS = {
    "administrative_division": (AdministrativeRegion, "administrative_region_id"),
    "city": (City, "city_id"),
    "lake": (Lake, "lake_id"),
    "mountain": (Mountain, "mountain_id"),
    "river": (River, "river_id"),
}


def _upsert_legacy_entity(
    db,
    entity_type: str,
    name: str,
    link_column: str,
    legacy_id: int,
    description: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    metadata: dict | None = None,
) -> GeographicEntity:
    normalized_name = normalize_geographic_name(name)
    link = db.scalar(
        select(GeographicEntityLegacyLink).where(
            getattr(GeographicEntityLegacyLink, link_column) == legacy_id
        )
    )
    entity = db.get(GeographicEntity, link.entity_id) if link else None
    if entity is None:
        entity = GeographicEntity(
            name=name,
            normalized_name=normalized_name,
            entity_type=entity_type,
            description=description,
            latitude=latitude,
            longitude=longitude,
            metadata_json=metadata or {},
        )
        db.add(entity)
        db.flush()
        db.add(
            GeographicEntityLegacyLink(
                entity_id=entity.id,
                **{link_column: legacy_id},
            )
        )
    else:
        entity.name = name
        entity.normalized_name = normalized_name
        entity.entity_type = entity_type
        entity.description = description
        entity.latitude = latitude
        entity.longitude = longitude
        entity.metadata_json = {**(entity.metadata_json or {}), **(metadata or {})}

    _upsert_name(
        db,
        entity,
        {
            "name": name,
            "language_code": "en",
            "name_type": "official",
            "is_preferred": True,
            "source": "Phase 10 database",
        },
    )
    return entity


def _named_entity(db, entity_type: str, name: str) -> GeographicEntity:
    normalized_name = normalize_geographic_name(name)
    entities = list(
        db.scalars(
            select(GeographicEntity).where(
                GeographicEntity.entity_type == entity_type,
                GeographicEntity.normalized_name == normalized_name,
            )
        ).all()
    )
    if len(entities) > 1:
        raise ValueError(
            f"Multiple {entity_type} entities already match '{name}'."
        )
    if entities:
        return entities[0]
    entity = GeographicEntity(
        name=name,
        normalized_name=normalized_name,
        entity_type=entity_type,
        metadata_json={},
    )
    db.add(entity)
    db.flush()
    _upsert_name(
        db,
        entity,
        {
            "name": name,
            "language_code": "en",
            "name_type": "official",
            "is_preferred": True,
            "source": "Phase 10 database",
        },
    )
    return entity


def _merge_entities(
    db,
    target: GeographicEntity,
    sources: list[GeographicEntity],
) -> GeographicEntity:
    for source in sources:
        if source.id == target.id:
            continue
        if source.entity_type != target.entity_type:
            raise ValueError("Cannot merge geographic entities of different types.")

        for name in list(
            db.scalars(
                select(GeographicEntityName).where(
                    GeographicEntityName.entity_id == source.id
                )
            ).all()
        ):
            duplicate = db.scalar(
                select(GeographicEntityName).where(
                    GeographicEntityName.entity_id == target.id,
                    GeographicEntityName.normalized_name == name.normalized_name,
                    GeographicEntityName.language_code == name.language_code,
                    GeographicEntityName.name_type == name.name_type,
                )
            )
            if duplicate is None:
                name.entity_id = target.id
            else:
                duplicate.is_preferred = duplicate.is_preferred or name.is_preferred
                db.delete(name)

        for identifier in db.scalars(
            select(GeographicEntityExternalIdentifier).where(
                GeographicEntityExternalIdentifier.entity_id == source.id
            )
        ).all():
            identifier.entity_id = target.id

        for link in db.scalars(
            select(GeographicEntityLegacyLink).where(
                GeographicEntityLegacyLink.entity_id == source.id
            )
        ).all():
            link.entity_id = target.id

        relationships = list(
            db.scalars(
                select(GeographicEntityRelationship).where(
                    (GeographicEntityRelationship.source_entity_id == source.id)
                    | (GeographicEntityRelationship.target_entity_id == source.id)
                )
            ).all()
        )
        for relation in relationships:
            source_id = (
                target.id
                if relation.source_entity_id == source.id
                else relation.source_entity_id
            )
            target_id = (
                target.id
                if relation.target_entity_id == source.id
                else relation.target_entity_id
            )
            if source_id == target_id:
                db.delete(relation)
                continue
            duplicate = db.scalar(
                select(GeographicEntityRelationship).where(
                    GeographicEntityRelationship.source_entity_id == source_id,
                    GeographicEntityRelationship.target_entity_id == target_id,
                    GeographicEntityRelationship.relationship_type
                    == relation.relationship_type,
                    GeographicEntityRelationship.id != relation.id,
                )
            )
            if duplicate is not None:
                duplicate.description = duplicate.description or relation.description
                duplicate.attributes_json = {
                    **(relation.attributes_json or {}),
                    **(duplicate.attributes_json or {}),
                }
                db.delete(relation)
            else:
                relation.source_entity_id = source_id
                relation.target_entity_id = target_id

        target.description = target.description or source.description
        target.latitude = target.latitude if target.latitude is not None else source.latitude
        target.longitude = (
            target.longitude if target.longitude is not None else source.longitude
        )
        target.metadata_json = {
            **(source.metadata_json or {}),
            **(target.metadata_json or {}),
        }
        db.flush()
        db.delete(source)
    return target


def bridge_phase10_records(db) -> None:
    country_entities: dict[int, GeographicEntity] = {}
    countries = list(db.scalars(select(Country).order_by(Country.id)).all())
    for country in countries:
        entity = _upsert_legacy_entity(
            db,
            "country",
            country.name,
            "country_id",
            country.id,
            description=country.official_name,
            latitude=country.latitude,
            longitude=country.longitude,
            metadata={
                "iso_alpha2": country.iso_alpha2,
                "iso_alpha3": country.iso_alpha3,
                "continent": country.continent,
                "region": country.region,
            },
        )
        country_entities[country.id] = entity
        for authority, identifier in (
            ("iso_3166_1_alpha2", country.iso_alpha2),
            ("iso_3166_1_alpha3", country.iso_alpha3),
        ):
            if identifier:
                _upsert_identifier(
                    db,
                    entity,
                    {"authority": authority, "identifier": identifier},
                )
        if country.official_name and country.official_name != country.name:
            _upsert_name(
                db,
                entity,
                {
                    "name": country.official_name,
                    "language_code": "en",
                    "name_type": "official",
                    "source": "Phase 10 database",
                },
            )
        if country.continent:
            continent = _named_entity(db, "continent", country.continent)
            _upsert_relationship(db, entity, continent, "in_continent")

    for region in db.scalars(select(AdministrativeRegion)).all():
        country_entity = country_entities.get(region.country_id)
        if country_entity is None:
            raise ValueError(f"Region {region.id} references an unknown country.")
        entity = _upsert_legacy_entity(
            db,
            "administrative_division",
            region.name,
            "administrative_region_id",
            region.id,
            metadata={
                "region_type": region.region_type,
                "capital": region.capital,
            },
        )
        _upsert_relationship(db, entity, country_entity, "part_of")

    for city in db.scalars(select(City)).all():
        country_entity = country_entities.get(city.country_id)
        if country_entity is None:
            raise ValueError(f"City {city.id} references an unknown country.")
        entity = _upsert_legacy_entity(
            db,
            "city",
            city.name,
            "city_id",
            city.id,
            metadata={
                "population": city.population,
                "population_year": city.year,
                "is_largest": bool(city.is_largest),
            },
        )
        _upsert_relationship(db, entity, country_entity, "located_in")

    for mountain in db.scalars(select(Mountain)).all():
        country_entity = country_entities.get(mountain.country_id)
        if country_entity is None:
            raise ValueError(f"Mountain {mountain.id} references an unknown country.")
        entity = _upsert_legacy_entity(
            db,
            "mountain",
            mountain.name,
            "mountain_id",
            mountain.id,
            metadata={
                "elevation_m": mountain.elevation_m,
                "mountain_range": mountain.mountain_range,
                "is_highest": bool(mountain.is_highest),
            },
        )
        _upsert_relationship(db, entity, country_entity, "located_in")
        if mountain.mountain_range:
            mountain_range = _named_entity(
                db,
                "mountain_range",
                mountain.mountain_range,
            )
            _upsert_relationship(db, entity, mountain_range, "part_of")

    for river in db.scalars(select(River)).all():
        country_entity = country_entities.get(river.country_id)
        if country_entity is None:
            raise ValueError(f"River {river.id} references an unknown country.")
        entity = _upsert_legacy_entity(
            db,
            "river",
            river.name,
            "river_id",
            river.id,
            metadata={
                "length_km": river.length_km,
                "note": river.note,
            },
        )
        _upsert_relationship(db, entity, country_entity, "flows_through")

    for lake in db.scalars(select(Lake)).all():
        country_entity = country_entities.get(lake.country_id)
        if country_entity is None:
            raise ValueError(f"Lake {lake.id} references an unknown country.")
        entity = _upsert_legacy_entity(
            db,
            "lake",
            lake.name,
            "lake_id",
            lake.id,
            metadata={
                "area_km2": lake.area_km2,
                "note": lake.note,
            },
        )
        _upsert_relationship(db, entity, country_entity, "located_in")

    for border in db.scalars(select(Border)).all():
        source = country_entities.get(border.country_id)
        target = country_entities.get(border.neighbor_id)
        if source is None or target is None:
            raise ValueError(f"Border {border.id} references an unknown country.")
        _upsert_relationship(db, source, target, "borders")


def _find_or_create_entity(db, record: dict) -> GeographicEntity:
    name = record["name"].strip()
    normalized_name = normalize_geographic_name(name)
    entity_type = GeographicEntityType(record["entity_type"]).value
    by_name = list(
        db.scalars(
            select(GeographicEntity).where(
                GeographicEntity.entity_type == entity_type,
                GeographicEntity.normalized_name == normalized_name,
            )
        ).all()
    )
    legacy_entities: list[GeographicEntity] = []
    for reference in record.get("legacy_links", []):
        legacy_record, link_column = _legacy_record(db, reference)
        if legacy_record is None:
            raise ValueError(
                f"Legacy {reference['type']} record was not found for '{name}'."
            )
        link = db.scalar(
            select(GeographicEntityLegacyLink).where(
                getattr(GeographicEntityLegacyLink, link_column)
                == legacy_record.id
            )
        )
        if link is not None:
            linked_entity = db.get(GeographicEntity, link.entity_id)
            if linked_entity is None:
                raise ValueError(f"Legacy link for '{name}' has no entity.")
            if all(item.id != linked_entity.id for item in legacy_entities):
                legacy_entities.append(linked_entity)

    external_entity = None
    for identifier in record.get("external_identifiers", []):
        authority = normalize_authority(identifier["authority"])
        value = validate_external_identifier(authority, identifier["identifier"])
        existing_identifier = db.scalar(
            select(GeographicEntityExternalIdentifier).where(
                GeographicEntityExternalIdentifier.authority == authority,
                GeographicEntityExternalIdentifier.identifier == value,
            )
        )
        if existing_identifier is not None:
            resolved = db.get(GeographicEntity, existing_identifier.entity_id)
            if external_entity is not None and external_entity.id != resolved.id:
                raise ValueError(
                    f"External identifiers resolve to different entities for '{name}'."
                )
            external_entity = resolved

    entity = legacy_entities[0] if legacy_entities else external_entity
    if legacy_entities:
        if any(item.entity_type != entity_type for item in legacy_entities):
            raise ValueError(f"Legacy links for '{name}' have conflicting entity types.")
        if external_entity is not None and external_entity.id != legacy_entities[0].id:
            raise ValueError(
                f"Legacy links and external identifiers resolve to different entities for '{name}'."
            )
        candidate_ids = {item.id for item in by_name}
        legacy_ids = {item.id for item in legacy_entities}
        if any(item.id not in candidate_ids for item in legacy_entities):
            raise ValueError(
                f"Legacy links for '{name}' do not match its existing name/type."
            )
        if len(by_name) > 1 and candidate_ids - legacy_ids and external_entity is None:
            raise ValueError(
                f"Multiple {entity_type} entities match '{name}'; "
                "provide legacy links for each matching record or an external identifier."
            )
        entity = _merge_entities(db, entity, legacy_entities[1:])
    elif external_entity is not None:
        if by_name and external_entity.id not in {item.id for item in by_name}:
            raise ValueError(
                f"Name and external identifier resolve to different entities for '{name}'."
            )
        entity = external_entity
    elif len(by_name) == 1:
        entity = by_name[0]
    elif len(by_name) > 1:
        raise ValueError(
            f"Multiple {entity_type} entities match '{name}'; "
            "provide legacy links or an authoritative external identifier."
        )

    if entity is None:
        entity = GeographicEntity(
            name=name,
            normalized_name=normalized_name,
            entity_type=entity_type,
            description=record.get("description"),
            latitude=record.get("latitude"),
            longitude=record.get("longitude"),
            metadata_json=record.get("metadata", {}),
        )
        db.add(entity)
        db.flush()
    else:
        entity.name = name
        entity.normalized_name = normalized_name
        entity.entity_type = entity_type
        entity.description = record.get("description")
        entity.latitude = record.get("latitude")
        entity.longitude = record.get("longitude")
        entity.metadata_json = {
            **(entity.metadata_json or {}),
            **(record.get("metadata") or {}),
        }

    _upsert_name(
        db,
        entity,
        {
            "name": name,
            "language_code": "en",
            "name_type": "official",
            "is_preferred": True,
            "source": "geographic_entities_seed.json",
        },
    )
    for name_record in record.get("names", []):
        _upsert_name(db, entity, name_record)
    for identifier in record.get("external_identifiers", []):
        _upsert_identifier(db, entity, identifier)
    return entity


def _upsert_name(db, entity: GeographicEntity, record: dict) -> None:
    name = record["name"].strip()
    normalized_name = normalize_geographic_name(name)
    language_code = normalize_language_code(record.get("language_code"))
    name_type = GeographicNameType(record.get("name_type", "alternate")).value
    existing = db.scalar(
        select(GeographicEntityName).where(
            GeographicEntityName.entity_id == entity.id,
            GeographicEntityName.normalized_name == normalized_name,
            GeographicEntityName.language_code == language_code,
            GeographicEntityName.name_type == name_type,
        )
    )
    if existing is None:
        db.add(
            GeographicEntityName(
                entity_id=entity.id,
                name=name,
                normalized_name=normalized_name,
                language_code=language_code,
                name_type=name_type,
                is_preferred=record.get("is_preferred", False),
                source=record.get("source"),
            )
        )
    else:
        existing.name = name
        existing.is_preferred = record.get("is_preferred", False)
        existing.source = record.get("source")


def _upsert_identifier(db, entity: GeographicEntity, record: dict) -> None:
    authority = normalize_authority(record["authority"])
    identifier = validate_external_identifier(authority, record["identifier"])
    existing = db.scalar(
        select(GeographicEntityExternalIdentifier).where(
            GeographicEntityExternalIdentifier.authority == authority,
            GeographicEntityExternalIdentifier.identifier == identifier,
        )
    )
    if existing is not None and existing.entity_id != entity.id:
        raise ValueError(
            f"External identifier {authority}:{identifier} is assigned to another entity."
        )
    if existing is None:
        db.add(
            GeographicEntityExternalIdentifier(
                entity_id=entity.id,
                authority=authority,
                identifier=identifier,
                uri=record.get("uri"),
            )
        )
    elif record.get("uri"):
        existing.uri = record["uri"]


def _legacy_record(db, reference: dict):
    legacy_type = reference["type"]
    if legacy_type == "country":
        record = db.scalar(
            select(Country).where(Country.iso_alpha2 == reference["iso_alpha2"].upper())
        )
        return record, "country_id"

    model_and_link_column = LEGACY_MODELS.get(legacy_type)
    if model_and_link_column is None:
        raise ValueError(f"Unsupported legacy entity type '{legacy_type}'.")
    model, link_column = model_and_link_column
    country = db.scalar(
        select(Country).where(
            Country.iso_alpha2 == reference["country_iso_alpha2"].upper()
        )
    )
    if country is None:
        raise ValueError(
            f"Legacy country {reference['country_iso_alpha2']} was not found."
        )
    record = db.scalar(
        select(model).where(
            model.country_id == country.id,
            func.lower(model.name) == reference["name"].strip().lower(),
        )
    )
    return record, link_column


def _link_legacy_record(db, entity: GeographicEntity, entity_record: dict) -> None:
    for reference in entity_record.get("legacy_links", []):
        record, link_column = _legacy_record(db, reference)
        if record is None:
            raise ValueError(
                f"Legacy {reference['type']} record was not found for "
                f"'{entity_record['name']}'."
            )
        existing = db.scalar(
            select(GeographicEntityLegacyLink).where(
                getattr(GeographicEntityLegacyLink, link_column) == record.id
            )
        )
        if existing is not None:
            if existing.entity_id != entity.id:
                raise ValueError(
                    f"Legacy {reference['type']} record {record.id} is linked "
                    "to another geographic entity."
                )
            continue
        db.add(
            GeographicEntityLegacyLink(
                entity_id=entity.id,
                **{link_column: record.id},
            )
        )


def _upsert_relationship(
    db,
    source: GeographicEntity,
    target: GeographicEntity,
    relationship_type: str,
) -> None:
    normalized_type = GeographicRelationshipType(relationship_type).value
    existing = db.scalar(
        select(GeographicEntityRelationship).where(
            GeographicEntityRelationship.source_entity_id == source.id,
            GeographicEntityRelationship.target_entity_id == target.id,
            GeographicEntityRelationship.relationship_type == normalized_type,
        )
    )
    if existing is None:
        db.add(
            GeographicEntityRelationship(
                source_entity_id=source.id,
                target_entity_id=target.id,
                relationship_type=normalized_type,
            )
        )


def ingest(db, dataset: dict) -> None:
    bridge_phase10_records(db)
    entities: dict[str, GeographicEntity] = {}
    records_by_key: dict[str, dict] = {}
    for record in dataset.get("entities", []):
        key = record["key"]
        if key in entities:
            raise ValueError(f"Duplicate entity key '{key}'.")
        entities[key] = _find_or_create_entity(db, record)
        records_by_key[key] = record

    for key, record in records_by_key.items():
        _link_legacy_record(db, entities[key], record)
        for relation in record.get("relationships", []):
            target = entities.get(relation["target"])
            if target is None:
                raise ValueError(
                    f"Unknown relationship target '{relation['target']}' for '{key}'."
                )
            _upsert_relationship(
                db,
                entities[key],
                target,
                relation["relationship_type"],
            )

    for relation in dataset.get("relationships", []):
        source = entities.get(relation["source"])
        target = entities.get(relation["target"])
        if source is None or target is None:
            raise ValueError(
                f"Unknown entity in relationship {relation['source']} -> {relation['target']}."
            )
        _upsert_relationship(
            db,
            source,
            target,
            relation["relationship_type"],
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest geographic entity seed data")
    parser.add_argument(
        "--data",
        default="data/processed/geographic_entities_seed.json",
    )
    parser.add_argument("--database-url", default=None)
    args = parser.parse_args()

    engine = create_engine(args.database_url or get_settings().DATABASE_URL)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    dataset = json.loads(Path(args.data).read_text(encoding="utf-8"))
    try:
        with Session() as db:
            ingest(db, dataset)
            db.commit()
    except (KeyError, ValueError) as error:
        print(f"Geographic entity ingestion failed: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()
    print("Geographic entity ingestion complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
