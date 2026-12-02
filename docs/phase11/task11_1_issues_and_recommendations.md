# Task 11.1 — Issues and recommendations

This list summarizes verified audit findings and a suggested order. It does not apply the fixes.

## Blocking before migration or new schema work

### 1. Live database has no Alembic revision state — Critical

The active SQLite database contains data but no `alembic_version` table; the application creates tables through `Base.metadata.create_all()`. Do not assume it is at revision 0006. Decide how to back up and baseline this database before applying future migrations.

### 2. Migration and ORM metadata drift — Critical

Comparison after applying revisions 0001–0006 to a temporary SQLite database found migration-only timestamp columns, missing ORM index metadata, and nullability/default differences. Reconcile intended schema and review migration operations manually before generating or applying revision 0007.

### 3. RAG query endpoint returns HTTP 500 — High

The retriever accesses `chunk.document.title`, but the `DocumentChunk` model lacks the `document` relationship. Fix the model/retriever contract and add a query-path regression test.

## High-priority correctness and baseline issues

### 4. Full backend test suite is failing — High

The captured full-suite report lists 30 failed cases. Stale endpoint paths account for some failures; RAG relationship and Turkish demonym behavior account for others. Align tests to the supported API and repair the underlying behavior, then require a green full-suite run.

### 5. Statistics page omits available metrics — High

`safe(fn)` awaits the function object rather than invoking it. Population and GDP values therefore render as `n/a` even when the API/database has data. Invoke the callback and add a focused frontend regression check.

### 6. Database engine differs between Compose and application — High

Compose starts PostgreSQL, but the tested backend uses SQLite. Select and document the intended database for local and deployment workflows; align environment configuration, migrations, setup steps, and validation with that decision.

## Follow-up quality improvements

### 7. Country resolution misses a common demonym — Medium

The “Turkish” query case failed in the full test run. Add representative demonym coverage and make country-resolution behavior testable independently.

### 8. API path documentation and tests are inconsistent — Medium

Some tests and documented examples use `/api/chat` or `/api/compare`, while the app mounts `/api/v1`. Keep all examples, test clients, and frontend requests aligned with the intended versioned contract.

### 9. Seed data is limited and freshness is unclear — Medium

Only eight countries are covered, the cities table is empty, and current events are demo entries with no verified live update pipeline. Clearly label the scope and define source, freshness, and provenance requirements before expanding product claims.

### 10. Frontend regression coverage is absent — Medium

The production build succeeds, but no frontend test script was present. Add a small repeatable check for the Statistics data path and core API-backed page behavior.

## Suggested order

1. Choose the supported DB engine and establish a safe migration baseline.
2. Reconcile ORM metadata with revisions 0001–0006; do not generate or run 0007 before this is reviewed.
3. Fix RAG relationship/retrieval behavior and demonym resolution.
4. Align tests and documentation to `/api/v1`, then run the full backend suite.
5. Fix Statistics rendering and add frontend regression coverage.
6. Document the eight-country dataset as demo scope and define data freshness/provenance before claiming broad coverage.
