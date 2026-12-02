# Task 11.1 — Test and verification baseline

**Audit date:** 2026-12-02

## Backend tests

The full backend `pytest -q` run exited unsuccessfully. The captured failure report lists **30 failed test cases**. The report did not preserve a reliable final pass count. Failures fall into at least these categories:

- Tests using stale `/api/chat` and `/api/compare` paths instead of the mounted `/api/v1/...` routes.
- RAG retrieval expecting `DocumentChunk.document`, which is not defined on the model.
- Country query analysis not recognizing the “Turkish” demonym.

Focused groups passed during the same audit cycle:

| Focused test group | Result |
|---|---:|
| Infrastructure API | 5 passed |
| Economy, history, culture, and movies APIs | 15 passed |
| Current-events API | 3 passed |
| Culture-intent regression case | 1 passed |

These focused passes do not override the failing full-suite baseline. The culture-intent regression case and its implementation were already in the working tree at audit time.

## Frontend and API checks

- Frontend production build: passed with `npm.cmd run build`.
- Browser smoke check: Home, Countries, Country Profile, Compare, Chatbot, Current Events, Statistics, and About loaded.
- API smoke checks: health, country list/detail, chat, comparison, and current events succeeded.
- RAG query: returned HTTP 500.
- Statistics: page rendered, but population and GDP cells showed `n/a` despite seeded records.
- No frontend test script was present in the package scripts.

## Environment notes

- Backend container runtime: Python 3.12.
- Host: Python 3.12 and 3.14 available; no `backend/.venv` was present.
- Frontend tooling: Node 24.18.1 and npm 11.16.0.
- Compose defines PostgreSQL, but the tested backend configuration uses SQLite.
- Package installation output previously reported two dependency audit advisories (one moderate and one high); a full dependency audit and remediation review were not part of this test baseline.

## Baseline acceptance

The current baseline is not green. Before adding Phase 11 schema/features, align tests with the API contract, fix RAG retrieval, address demonym coverage, and rerun the complete backend suite. Add frontend regression coverage for the Statistics callback bug and verify all seeded values render.
