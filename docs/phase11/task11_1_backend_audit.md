# Task 11.1 — Backend audit

## Structure and request flow

The FastAPI application is assembled in `backend/app/main.py`. During application lifespan it configures logging and calls `Base.metadata.create_all`; it imports `app.models` so model classes register with shared metadata. The health and versioned API routers are mounted under the configured `API_V1_PREFIX`, currently `/api/v1`.

The backend follows a layered pattern:

1. API route modules accept HTTP requests and obtain a database session.
2. Services coordinate country lookup and domain behavior.
3. Repositories query SQLAlchemy models.
4. Pydantic schemas shape responses.

The models cover countries and geography, demographics, economy, culture/history, infrastructure, media, sources/provenance, current events, and RAG documents/chunks. Ingestion scripts load the processed JSON and knowledge-base content.

## Configuration and runtime

- Configuration is loaded through Pydantic Settings in `backend/app/core/config.py`; defaults include SQLite and `/api/v1`.
- The active environment uses SQLite. Do not copy or disclose `.env`; only the non-secret configuration behavior is recorded here.
- `backend/app/database/session.py` creates the SQLAlchemy engine and session factory. `init_db()` uses `create_all` and explicitly leaves schema evolution to Alembic.
- Compose defines a PostgreSQL service, but the active `DATABASE_URL` points to SQLite, so PostgreSQL is not the database backing the tested API.
- The backend container uses Python 3.12. The host has Python 3.12 and 3.14 available; a repository-local `backend/.venv` was not present.
- The API has no root route (`GET /` returns 404); use `/docs` and `/api/v1/health` for the observed documentation and health endpoints.

## API smoke checks

| Request | Observed result |
|---|---|
| `GET /docs` | 200 |
| `GET /api/v1/health` | 200 |
| `GET /api/v1/countries` | 200 |
| Country detail | 200 |
| Chat request | 200 |
| Comparison request | 200 |
| Current-events request | 200 |
| `POST /api/v1/rag/query` | 500 |

These are point-in-time smoke checks, not a guarantee of every route or every input.

## Findings

### RAG retrieval fails

`backend/app/rag/retriever.py` reads `chunk.document.title`, but the `DocumentChunk` model in `backend/app/models/rag.py` does not define the corresponding `document` relationship. The live query endpoint consequently raises an error instead of returning grounded results. The model relationship and retrieval behavior need to be reconciled, with a regression test that exercises the actual query path.

### Test/API path mismatch

Several tests call stale `/api/chat` or `/api/compare` paths while the app mounts the current API at `/api/v1`. These tests fail at routing rather than validating current endpoint behavior. Update tests and route documentation to the intended API contract; add compatibility routes only if they are an explicit product requirement.

### Demonym recognition gap

The full test run includes a failure to recognize “Turkish.” Expand country-name/demonym coverage and add focused tests before relying on natural-language country resolution.

### Existing culture-intent improvement

The current working tree includes a culture intent rule and a regression test for culture questions. The focused case passed and the live culture question returned culture-specific content. This was present in the audit snapshot but is not one of the audit-document changes.

### Startup and database behavior

The application currently creates tables at startup with `create_all`, while the session module says schema evolution belongs to Alembic. Because the live SQLite database has no Alembic version table and migration metadata differs from the ORM, startup creation does not establish a trustworthy migration baseline. See [database audit](./task11_1_database_audit.md) and [migration audit](./task11_1_migration_audit.md).

## Priority

Resolve RAG retrieval and establish a green test baseline before treating chatbot/RAG behavior as production-ready. Decide whether SQLite or PostgreSQL is the supported runtime database, then align Compose, configuration, migration state, and setup documentation with that decision.
