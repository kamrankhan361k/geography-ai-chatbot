# Task 11.1 — Database and data-model audit

## Database configuration and observed state

The backend is configured through `DATABASE_URL` in `backend/app/core/config.py`. The active runtime points to SQLite. Although `docker-compose.yml` defines PostgreSQL, the tested application is not using that service. PostgreSQL behavior and migration compatibility were not established by this audit.

The live SQLite database contains application tables and seeded records, but no `alembic_version` table. This is consistent with the startup call to `Base.metadata.create_all()` and means the live schema is not recorded as being at Alembic revision 0006.

## Model coverage

The SQLAlchemy model set spans:

- **Core geography:** countries, regions, cities, borders, mountains, rivers, lakes, and language associations.
- **Country attributes:** population, climate, economy, currency, internet, roads, railways, ports, airports, and related infrastructure.
- **Culture and history:** languages, traditions, festivals, foods, landmarks, historical periods/events, and independence information.
- **People and media:** people, movies, TV shows, and film-industry data.
- **Shared/supporting records:** sources, trade items, trade partners, and data updates.
- **Knowledge retrieval:** documents and document chunks.

The model set is broad, but having a table does not mean the corresponding dataset is populated or globally complete.

## Observed SQLite row counts

The audit observed the following seeded coverage:

| Data group | Observed records |
|---|---:|
| Countries | 8 |
| Population records | 8 |
| Economy records | 8 |
| Climate records | 8 |
| Current events | 9 |
| People | 52 |
| Movies | 30 |
| TV shows | 15 |
| Knowledge documents | 7 |
| Document chunks | 14 |

The eight countries are Pakistan, Turkey, China, India, Germany, Japan, Switzerland, and Brazil. The `cities` and `data_updates` tables had no seeded rows at the time checked. See [dataset audit](./task11_1_dataset_audit.md) for seed-file coverage and limitations.

## Integrity and relationship findings

- The live database is SQLite and contains records, but its Alembic revision is unknown because there is no version table. Do not infer that it is at migration head.
- The RAG model is missing the `DocumentChunk.document` relationship expected by retrieval code. This is a model/repository contract defect and causes the RAG query 500.
- A temporary SQLite database was migrated through 0006 to compare migration-created schema against ORM metadata. Differences included migration-only timestamp columns (`countries.created_at`, `countries.updated_at`, `data_updates.updated_at`, `climates.retrieved_at`, and `populations.retrieved_at`), migration-created indexes missing from ORM metadata, and nullability/default differences on boolean-like fields such as `cities.is_largest`, country `landlocked`/`equator_crossed`, and `country_mountains.is_highest`.
- The ORM/migration differences must be reviewed before generating a new revision. Autogeneration could propose dropping columns or indexes or changing constraints.

## Decisions needed before further schema work

1. Select the supported database engine for local and Compose runs.
2. Establish a safe, backed-up process to bring the live database under Alembic version tracking, or document that it is disposable development data.
3. Reconcile ORM metadata and existing revisions; review a generated diff manually against the intended schema.
4. Fix and test the RAG document/chunk relationship.
5. Add integrity checks for country references and seed completeness where appropriate.

See [migration audit](./task11_1_migration_audit.md); no schema change was made during this audit.
