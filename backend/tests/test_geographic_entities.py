import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.api.v1.router import api_router
from app.database.session import Base, get_db
from app.models import (
    AdministrativeRegion,
    Country,
    GeographicEntity,
    GeographicEntityExternalIdentifier,
    GeographicEntityLegacyLink,
    GeographicEntityName,
    GeographicEntityRelationship,
    Mountain,
    River,
    Source,
)
from scripts.ingest.ingest_geographic_entities import ingest


@pytest.fixture()
def geographic_context():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine)()
    source = Source(name="Test source")
    test_session.add(source)
    country = Country(
        name="Pakistan",
        iso_alpha2="PK",
        iso_alpha3="PAK",
        continent="Asia",
    )
    china = Country(
        name="China",
        iso_alpha2="CN",
        iso_alpha3="CHN",
        continent="Asia",
    )
    switzerland = Country(
        name="Switzerland",
        iso_alpha2="CH",
        iso_alpha3="CHE",
        continent="Europe",
    )
    test_session.add_all(
        [
            country,
            china,
            switzerland,
        ]
    )
    test_session.flush()
    test_session.add_all(
        [
            AdministrativeRegion(
                country_id=country.id,
                name="Khyber Pakhtunkhwa",
                region_type="province",
            ),
            River(country_id=country.id, name="Indus"),
            Mountain(
                country_id=country.id,
                name="K2",
                elevation_m=8611,
                mountain_range="Karakoram",
                is_highest=True,
            ),
            Mountain(
                country_id=china.id,
                name="K2",
                elevation_m=8611,
                mountain_range="Karakoram",
                is_highest=True,
            ),
        ]
    )
    test_session.commit()

    test_app = FastAPI()
    test_app.include_router(api_router, prefix="/api/v1")

    def override_get_db():
        yield test_session

    test_app.dependency_overrides[get_db] = override_get_db
    with TestClient(test_app) as client:
        yield client, test_session
    test_session.close()
    engine.dispose()


def _create_entity(client, name, entity_type, **kwargs):
    return client.post(
        "/api/v1/geographic-entities",
        json={"name": name, "entity_type": entity_type, **kwargs},
    )


def test_search_names_types_and_update(geographic_context):
    client, _ = geographic_context
    created = _create_entity(
        client,
        "Peshawar",
        "city",
        latitude=34.0151,
        longitude=71.5249,
        names=[
            {
                "name": "پشاور",
                "language_code": "ur",
                "name_type": "local",
                "is_preferred": True,
            }
        ],
    )
    assert created.status_code == 201
    entity_id = created.json()["id"]

    results = client.get(
        "/api/v1/geographic-entities/search",
        params={"q": "پشاور", "entity_type": "city"},
    )
    assert results.status_code == 200
    assert [item["id"] for item in results.json()["items"]] == [entity_id]
    assert created.json()["metadata"] == {}
    assert {name["name"] for name in created.json()["names"]} == {"Peshawar", "پشاور"}

    alternate_name = client.post(
        f"/api/v1/geographic-entities/{entity_id}/names",
        json={"name": "City of Peshawar", "name_type": "alternate"},
    )
    assert alternate_name.status_code == 201
    names = client.get(f"/api/v1/geographic-entities/{entity_id}/names")
    assert "City of Peshawar" in {item["name"] for item in names.json()}

    parent = _create_entity(client, "Northern District", "administrative_division")
    relationship = client.post(
        f"/api/v1/geographic-entities/{entity_id}/relationships",
        json={
            "target_entity_id": parent.json()["id"],
            "relationship_type": "located_in",
        },
    )
    assert relationship.status_code == 201
    repeated_relationship = client.post(
        f"/api/v1/geographic-entities/{entity_id}/relationships",
        json={
            "target_entity_id": parent.json()["id"],
            "relationship_type": "located_in",
        },
    )
    assert repeated_relationship.status_code == 201
    assert repeated_relationship.json()["id"] == relationship.json()["id"]

    types = client.get("/api/v1/geographic-entities/types")
    assert "administrative_division" in {item["value"] for item in types.json()}

    updated = client.patch(
        f"/api/v1/geographic-entities/{entity_id}",
        json={"name": "Peshawar City"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Peshawar City"
    assert {
        (name["name"], name["name_type"])
        for name in updated.json()["names"]
    } >= {
        ("Peshawar City", "official"),
        ("Peshawar", "historical"),
    }
    partial_coordinates = client.patch(
        f"/api/v1/geographic-entities/{entity_id}",
        json={"latitude": 34.0},
    )
    assert partial_coordinates.status_code == 422


def test_external_identifier_validation_and_duplicate_detection(geographic_context):
    client, _ = geographic_context
    invalid = _create_entity(
        client,
        "Invalid city",
        "city",
        latitude=100,
        longitude=0,
    )
    assert invalid.status_code == 422
    invalid_type = _create_entity(client, "Unknown type", "countrylike")
    assert invalid_type.status_code == 422

    invalid_identifier = _create_entity(
        client,
        "Bad identifier",
        "city",
        external_identifiers=[
            {"authority": "wikidata", "identifier": "not-a-wikidata-id"}
        ],
    )
    assert invalid_identifier.status_code == 422

    first = _create_entity(
        client,
        "Sample Settlement",
        "city",
        external_identifiers=[
            {"authority": "GeoNames", "identifier": "12345"}
        ],
    )
    assert first.status_code == 201
    identifiers = client.get(
        f"/api/v1/geographic-entities/{first.json()['id']}/identifiers"
    )
    assert identifiers.status_code == 200
    assert identifiers.json()[0]["authority"] == "geonames"
    conflict = _create_entity(
        client,
        "Another Settlement",
        "city",
        external_identifiers=[
            {"authority": "geonames", "identifier": "12345"}
        ],
    )
    assert conflict.status_code == 409

    duplicate_candidates = client.get(
        "/api/v1/geographic-entities/duplicates",
        params={"name": "sample settlement", "entity_type": "city"},
    )
    assert duplicate_candidates.status_code == 200
    assert duplicate_candidates.json()[0]["id"] == first.json()["id"]

    by_identifier = client.get(
        "/api/v1/geographic-entities/by-identifier/geonames/12345"
    )
    assert by_identifier.status_code == 200
    assert by_identifier.json()["id"] == first.json()["id"]

    ambiguous_duplicate = _create_entity(client, "Sample Settlement", "city")
    assert ambiguous_duplicate.status_code == 409


def test_relationships_and_phase10_legacy_links(geographic_context):
    client, db = geographic_context
    seed_candidates = (
        Path(__file__).resolve().parents[2] / "data" / "processed"
        / "geographic_entities_seed.json",
        Path(__file__).resolve().parents[1] / "data" / "processed"
        / "geographic_entities_seed.json",
    )
    seed_path = next((path for path in seed_candidates if path.is_file()), None)
    assert seed_path is not None, "geographic entity seed data was not found"
    dataset = json.loads(seed_path.read_text(encoding="utf-8"))
    ingest(db, dataset)
    db.commit()
    before_rerun = (
        db.query(GeographicEntity).count(),
        db.query(GeographicEntityName).count(),
        db.query(GeographicEntityExternalIdentifier).count(),
        db.query(GeographicEntityRelationship).count(),
        db.query(GeographicEntityLegacyLink).count(),
    )
    ingest(db, dataset)
    db.commit()
    after_rerun = (
        db.query(GeographicEntity).count(),
        db.query(GeographicEntityName).count(),
        db.query(GeographicEntityExternalIdentifier).count(),
        db.query(GeographicEntityRelationship).count(),
        db.query(GeographicEntityLegacyLink).count(),
    )
    assert after_rerun == before_rerun

    china = client.get(
        "/api/v1/geographic-entities/search",
        params={"q": "China", "entity_type": "country"},
    )
    assert china.status_code == 200
    assert china.json()["total"] == 1
    k2 = client.get(
        "/api/v1/geographic-entities/search",
        params={"q": "K2", "entity_type": "mountain"},
    )
    assert k2.status_code == 200
    assert k2.json()["total"] == 1
    k2_id = k2.json()["items"][0]["id"]
    k2_links = db.scalars(
        select(GeographicEntityLegacyLink).where(
            GeographicEntityLegacyLink.entity_id == k2_id
        )
    ).all()
    assert len([link for link in k2_links if link.mountain_id is not None]) == 2

    search = client.get(
        "/api/v1/geographic-entities/search",
        params={"q": "Peshawar", "entity_type": "city"},
    )
    assert search.status_code == 200
    peshawar = search.json()["items"][0]

    relationships = client.get(
        f"/api/v1/geographic-entities/{peshawar['id']}/relationships"
    )
    assert relationships.status_code == 200
    assert {
        (item["relationship_type"], item["related_entity"]["name"])
        for item in relationships.json()
    } == {
        ("located_in", "Khyber Pakhtunkhwa"),
        ("located_in", "Pakistan"),
    }

    pakistan = db.scalar(
        select(GeographicEntity).where(
            GeographicEntity.entity_type == "country",
            GeographicEntity.normalized_name == "pakistan",
        )
    )
    assert pakistan is not None
    legacy_link = db.scalar(
        select(GeographicEntityLegacyLink).where(
            GeographicEntityLegacyLink.entity_id == pakistan.id
        )
    )
    assert legacy_link is not None
    assert legacy_link.country_id is not None
    pakistan_response = client.get(
        "/api/v1/geographic-entities/by-identifier/iso_3166_1_alpha2/PK"
    )
    assert pakistan_response.status_code == 200
    assert pakistan_response.json()["id"] == pakistan.id
    assert any(link.country_id is not None for link in pakistan.legacy_links)

    khyber = client.get(
        "/api/v1/geographic-entities/search",
        params={"q": "Khyber Pakhtunkhwa", "entity_type": "administrative_division"},
    )
    assert khyber.status_code == 200
    khyber_id = khyber.json()["items"][0]["id"]
    khyber_legacy = db.scalar(
        select(GeographicEntityLegacyLink).where(
            GeographicEntityLegacyLink.entity_id == khyber_id
        )
    )
    assert khyber_legacy is not None
    assert khyber_legacy.administrative_region_id is not None

    indus = db.scalar(
        select(GeographicEntity).where(
            GeographicEntity.entity_type == "river",
            GeographicEntity.normalized_name == "indus",
        )
    )
    assert indus is not None
    assert any(link.river_id is not None for link in indus.legacy_links)

    updated_relationship = client.post(
        f"/api/v1/geographic-entities/{peshawar['id']}/relationships",
        json={
            "target_entity_id": peshawar["id"],
            "relationship_type": "located_in",
        },
    )
    assert updated_relationship.status_code == 422
