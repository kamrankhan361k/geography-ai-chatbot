# Task 11.1 — Phase 10 project audit

**Audit date:** 2026-12-02  
**Scope:** Existing repository, local runtime, API behavior, database and migrations, frontend, datasets, and test baseline. This is a documentation-only audit; it does not begin Phase 11 feature work.

## Executive summary

The project is a working React/FastAPI geography application with seeded content for eight countries. The Docker backend and PostgreSQL service can start, and the frontend can run separately through Vite. The application currently uses SQLite, however, so the PostgreSQL container is not the database used by the API. Core pages and several API features were smoke-tested, but the project is **not ready to treat as a clean baseline for new schema work**:

- The full backend test run reports 30 failing cases.
- The RAG query endpoint returns HTTP 500 because retrieval expects an ORM relationship that is not defined.
- The Statistics page does not load population/economy data because a helper returns an uncalled function.
- Applying migrations 0001–0006 to a temporary database and comparing them with ORM metadata revealed schema drift. The live SQLite database has no Alembic version table.
- The eight-country dataset is useful for a demonstration but is not broad global coverage; cities are not seeded and current events are sample data rather than a verified live feed.

Do not generate or run migration 0007 until the migration/model drift and the intended database engine are resolved.

## Project shape and data flow

- **Frontend:** React 18 and Vite 5, with hash-based navigation and API calls routed through the frontend API helper.
- **Backend:** FastAPI application with versioned API routers under `/api/v1`, SQLAlchemy models/repositories/services, Pydantic schemas, and ingestion scripts.
- **Persistence:** SQLAlchemy uses the `DATABASE_URL` setting. The active runtime configuration uses SQLite. Compose also defines PostgreSQL, but that service is not currently the database used by the application.
- **Data:** Processed JSON seed files and Markdown knowledge-base documents are loaded by scripts under `scripts/ingest/`.
- **RAG:** Knowledge documents and chunks are present in the database, but the query path is currently broken (see [backend audit](./task11_1_backend_audit.md)).
- **Migrations:** Alembic revisions 0001–0006 form the current chain; the live SQLite database was initialized through SQLAlchemy `create_all`, not an applied/stamped Alembic revision.

See [README.md](../../README.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [backend/app/main.py](../../backend/app/main.py), [docker-compose.yml](../../docker-compose.yml), and [frontend/src/App.jsx](../../frontend/src/App.jsx).

## Runtime and verification snapshot

- `/docs`, `/api/v1/health`, country listing/detail, chat, comparison, and current-events requests returned successful responses during smoke checks.
- `GET /` returns 404; the application does not define a root route.
- `POST /api/v1/rag/query` returned HTTP 500.
- The frontend production build succeeded. Home, Countries, Country Profile, Compare, Chatbot, Current Events, Statistics, and About pages loaded; Statistics displayed `n/a` for population/GDP despite database records.
- Focused backend test groups passed; the full backend suite did not. Details are in [test baseline](./task11_1_test_baseline.md).
- No Phase 11 feature implementation or migration 0007 was performed for this audit.

## Worktree state at audit time

The working tree was already modified. It contains changes to `backend/app/ai/intents.py` and `backend/tests/test_query_analyzer.py` for the preceding culture-intent improvement, and generated log changes in `backend/logs/app.log`. These are not audit deliverables and were not reverted. The audit added only the eight documents in `docs/phase11/`.

## Readiness decision

**Status: usable for demonstration, not yet a reliable Phase 11 development baseline.** Address the blocking defects and reconcile schema ownership first. Detailed findings and ordered recommendations are in [issues and recommendations](./task11_1_issues_and_recommendations.md).
