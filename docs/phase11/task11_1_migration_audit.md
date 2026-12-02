# Task 11.1 — Migration audit

## Revision chain

The repository contains a linear Alembic history from revisions `0001` through `0006`; Alembic reports `0006` as the current head. All six revisions were applied successfully to a separate, temporary SQLite database during this audit.

The live application database is a different matter: it is SQLite, has no `alembic_version` table, and is initialized at application startup through SQLAlchemy `Base.metadata.create_all()`. Therefore the live database cannot be reported as stamped at revision 0006.

## Migration-to-model comparison

After applying revisions 0001–0006 to a temporary database, schema comparison identified drift:

- Columns present in migration-created schema but absent from ORM metadata: `countries.created_at`, `countries.updated_at`, `data_updates.updated_at`, `climates.retrieved_at`, and `populations.retrieved_at`.
- Several migration-created indexes are not represented in ORM metadata.
- Nullability/default differences exist for `cities.is_largest`, `countries.landlocked`, `countries.equator_crossed`, and `country_mountains.is_highest`.

The exact generated operations should be reviewed against the relevant model definitions and revision files before any revision is created. A naive autogenerate could propose destructive drops or unintended constraint changes.

## Safe next steps

1. Decide whether SQLite or PostgreSQL is the supported development/runtime target.
2. Determine how the existing SQLite database is to be preserved, backed up, and brought under migration tracking.
3. Reconcile model definitions with the intended schema represented by revisions 0001–0006 (or deliberately revise the migration history if the team has an approved baseline strategy).
4. Run comparison and migration tests against disposable databases for every supported engine.
5. Review the generated migration operations manually, including index and nullability changes, before applying them anywhere.

**Migration 0007 was neither created nor run.** It must remain blocked until the schema drift and live-database revision state are resolved.
