# Phase 11.2 — Geographic entity foundation

## Design

The foundation adds a shared `geographic_entities` registry with a unique integer ID, canonical name, normalized search name, entity type, optional description and point coordinates, JSON metadata, and timestamps. Entity types are stored as strings rather than a database enum; the initial supported vocabulary is exposed by `GET /api/v1/geographic-entities/types` and can be extended in application validation without changing the table schema.

Supporting tables keep variable data normalized:

- `geographic_entity_names` stores official, local, historical, alternate, abbreviated, transliterated, endonym, and exonym names, with optional BCP-47-style language tags.
- `geographic_entity_external_identifiers` stores authority/value pairs and enforces global uniqueness for each authority/value. GeoNames, Wikidata, and ISO 3166 formats receive input validation; other authorities are supported as strings.
- `geographic_entity_relationships` stores directed, typed connections between entity IDs, including `part_of`, `located_in`, `flows_through`, `contains`, and related types.
- `geographic_entity_legacy_links` maps registry entities to existing Phase 10 records through typed foreign keys. Existing Phase 10 tables are unchanged; no duplicate city/river/mountain tables were added.

Names are normalized using Unicode NFKC and case folding. Name collisions are not globally prohibited because different places can legitimately share names. `GET /duplicates` reports exact-name candidates by type; entity creation returns 409 for an unresolved same-name/type candidate when no parent context or external ID is provided. External identifier uniqueness prevents duplicate mappings for authoritative IDs.

Coordinates must be supplied as a pair and are range-checked both in request validation and in the database. Entity and relationship types are validated at the API boundary.

## Initial entity types

`country`, `territory`, `continent`, `region`, `administrative_division`, `city`, `town`, `village`, `mountain`, `mountain_range`, `river`, `lake`, `ocean`, `sea`, `island`, `desert`, `forest`, `valley`, `plateau`, `volcano`, and `physical_feature`.

## API

All endpoints are mounted under `/api/v1/geographic-entities`:

| Method and path | Purpose |
|---|---|
| `GET /types` | Return supported entity types |
| `GET /search?q=...&entity_type=...&limit=...&offset=...` | Search canonical and alternative names |
| `GET /duplicates?name=...&entity_type=...` | Find exact-name duplicate candidates |
| `POST /` | Create an entity with optional names, identifiers, and initial relationships |
| `GET /{id}` | Retrieve entity details, names, identifiers, and legacy links |
| `PATCH /{id}` | Update entity fields; a renamed canonical name is retained as historical |
| `GET, POST /{id}/names` | Retrieve or add alternative names |
| `GET, POST /{id}/identifiers` | Retrieve or add external identifiers |
| `GET, POST /{id}/relationships` | Retrieve direct incoming/outgoing relations or add a directed relation |
| `GET /by-identifier/{authority}/{identifier}` | Resolve an entity using an external identifier |

Example:

```text
GET /api/v1/geographic-entities/search?q=Peshawar&entity_type=city
GET /api/v1/geographic-entities/{peshawar_id}/relationships
```

The seeded Peshawar entity has `located_in` relationships to Khyber Pakhtunkhwa and Pakistan. Khyber Pakhtunkhwa also has a `part_of` relationship to Pakistan. The Peshawar and province point coordinates are approximate. Pakistan, Khyber Pakhtunkhwa, K2, and Indus are linked to matching existing Phase 10 rows; the existing `cities` table had no Peshawar row, so no artificial population record was created. K2's Pakistan and China rows are explicitly unified as one mountain entity with both legacy links.

In addition to the five starter entities, ingestion bridges the existing Phase 10 country, administrative-region, city, mountain, river, lake, and border rows into the common registry. It retains distinct legacy rows as distinct entities unless an explicit seed/external identifier establishes identity, avoiding accidental merging of same-name places. Continent and mountain-range nodes are created where referenced by existing records.

## Database and migration safety

Migration `0007_geographic_entities` adds only the five new foundation tables and does not alter existing Phase 10 tables. It was applied and compared against ORM metadata on a disposable SQLite database; the new tables had no metadata differences. The comparison still reports known Phase 10 migration/model drift.

The active SQLite database has no `alembic_version` table. Migration 0007 was therefore **not** applied or stamped against it. Running the seed script calls `Base.metadata.create_all()` to create missing tables and then inserts/upserts only the starter entities and links. Before using Alembic on the existing database, reconcile its revision state and the previously recorded schema drift.

## Seed ingestion

From the repository root with the Docker backend running:

```powershell
docker compose exec -T backend python scripts/ingest/ingest_geographic_entities.py
```

The script is repeatable and explicitly fails if a requested Phase 10 legacy record is missing or already linked to a different entity. It bridges the current Phase 10 dataset and adds a small curated integration example; this is not global geographic coverage.

## Verification

`backend/tests/test_geographic_entities.py` verifies creation, retrieval, update/renamed-name history, multilingual search, type filtering, external-ID validation and uniqueness, duplicate detection, relationship queries, legacy links, and repeatable ingestion. The full backend suite still has pre-existing failures documented in [Task 11.1 test baseline](./task11_1_test_baseline.md); those failures were not included in this task's scope.
