# Geography AI Chatbot

AI-Powered Geography Information & Country Intelligence Chatbot.
Hybrid architecture: structured SQL database + RAG + LLM + current-events layer.

## Phase 11a — Benchmark Dataset (section 44)
- `scripts/evaluation/generate_benchmark.py` derives 400 questions with ground-truth expected answers from the seed data
- `data/evaluation/benchmark_dataset.json`: 100 factual / 50 comparison / 50 geo-relationship / 50 historical / 50 culture / 50 current-info / 50 multi-turn, with edge cases (misspellings -> suggestions, no invention)
- `docs/EVALUATION.md`: item schema + scoring plan for the evaluation runner

## Phase 11.2 — Geographic Entity Foundation
- Shared geographic entity registry with extensible string entity types, coordinates, descriptions, metadata, multilingual names, and validated external identifiers
- Separate relationship and legacy-link tables reuse existing Phase 10 country, region, city, mountain, river, and lake records without replacing them
- API: `/api/v1/geographic-entities/search`, `/{id}`, `/{id}/names`, `/{id}/identifiers`, and `/{id}/relationships`
- Starter data links Pakistan, Khyber Pakhtunkhwa, Peshawar, K2, and Indus; ingestion also bridges existing Phase 10 geography rows: `data/processed/geographic_entities_seed.json`
- Ingest with `docker compose exec -T backend python scripts/ingest/ingest_geographic_entities.py`
- Migration `0007_geographic_entities` is additive. The existing SQLite database is not Alembic-stamped, so the migration was validated on a disposable database and not applied to the live database.
- Design and API details: `docs/phase11/task11_2_geographic_entity_foundation.md`

## Phase 10 Status — Frontend (COMPLETE)
- SPA (React + Vite, no extra deps): Home, Countries, Country Profile, Compare, Chatbot, Current Events, Statistics, About
- Sections 32-35: hero search with live suggestions, popular countries, full profile page with quick-stats, comparison table with winners, chat UI with intent badges + source chips + data-year labels, events with dates/sources, sortable statistics table
- Hash routing, responsive CSS grid, vite proxy to :8000

## Phase 9 Status — Comparison Engine (COMPLETE)
- `POST /api/compare` — structured table across 16 fields (area, population, density, GDP, GDP per capita, growth, literacy, life expectancy, urbanization, internet, coastline, elevation, railways, independence, currency, exports) with per-row winner and reference years (section 21)
- Missing data marked 'n/a', never invented; winners only when both values exist
- Chat: 'Compare X and Y' -> table; superlatives ('Which one is larger?') resolve via session country-pair context
- Tests: endpoint, ISO-code lookup, 404+suggestions, missing-data honesty, chat table, context-pair follow-ups

## Phase 8 Status — Current Events (COMPLETE)
- Schema: `current_events` kept separate from static data (section 19) with event date, publication date, category, source, source URL, retrieval date
- Migration `0006_current_events`
- REST API: `GET /countries/{id}/current-events?category=&limit=` (category whitelist -> 422 otherwise)
- Chat: 'What has X done recently?' returns dated, sourced events; no events -> honest message
- Seed: real verifiable 2024 events (labeled demonstration data, no fabricated news) + `scripts/ingest/ingest_current_events.py` with dedup and hard validation; live news adapter marked TODO

## Phase 7 Status — RAG (COMPLETE)
- Pipeline: documents -> clean -> sentence-aware chunk (overlap) -> embed -> SQL vector store -> retrieve top-k -> generate with citations (section 24)
- `LocalEmbedding`: offline deterministic normalized hashing vectorizer behind `EmbeddingProvider` (section 27); TODO: swap for sentence-transformers
- Migration `0005_rag`; endpoints: `POST /api/rag/query`, `POST /api/rag/ingest-document`
- Chat fallback: UNKNOWN/descriptive questions answer from the knowledge base; no relevant chunk -> 'I don't have a reliable source' (section 45)
- 7 real knowledge-base documents (Indus Valley, Partition 1947, Ottoman Empire, Karakoram, Indus river system, qawwali, CPEC) + `scripts/ingest/ingest_knowledge_base.py`
- Tests: chunking bounds + overlap, embedding determinism/normalization/ranking, ingest idempotency, honest no-answer, chat RAG integration

## Phase 6 Status — Basic Chatbot (COMPLETE)
- `POST /api/chat` — analyze (intent + country + context) -> plan -> structured SQL retrieval -> render
- 26-intent taxonomy (section 23); country extraction incl. follow-up pronouns ('its', 'this country') with session context (section 36)
- Geographic relationship questions: landlocked / equator / borders-of / region — answered via SQL (section 22)
- MockLLMProvider behind LLMProvider interface — renders ONLY validated DB facts, cannot hallucinate (sections 25, 45)
- Honest placeholders: current events -> Phase 8, comparison -> Phase 9 (section 54)
- Tests: 19 analyzer unit tests + 14 chat API tests

## Phase 5 Status — Famous People and Movies (COMPLETE)
- Schema: people (category-indexed), movies (year-indexed, awards JSON), tv_shows, film_industries
- Migration `0004_people_movies`
- REST API: `/{id}/people?category=&limit=` (with category aliases), `/{id}/actors`, `/{id}/movies`, `/{id}/tv-shows`, `/{id}/film-industry`
- Seed: 50+ real public figures and 30+ internationally recognized films across the 8 countries + `scripts/ingest/ingest_people_movies.py`
- Tests: category filtering, aliases, convenience actor endpoint, chronological movies, awards integrity

## Phase 4 Status — Economy and Infrastructure (COMPLETE)
- Schema: economies (per year), currencies (dated exchange rates), trade_items, trade_partners, airports, railways, roads, ports, universities, internet_stats
- Migration `0003_economy_infrastructure`
- REST API: `/{id}/economy`, `/{id}/currency`, `/{id}/trade?direction=`, `/{id}/infrastructure`, `/{id}/airports?international_only=`, `/{id}/universities?public_only=&major_only=`, `/{id}/internet`
- Ingestion enforces: exchange_rate requires exchange_rate_date (section 10)
- Seed: `data/processed/economy_infrastructure_seed.json` + `scripts/ingest/ingest_economy_infrastructure.py`
- Tests: economy year+source, currency date, trade filters, airport/university filters, missing-data message

## Phase 3 Status — History and Culture (COMPLETE)
- Schema: independence, historical_periods, historical_events (BCE-aware sort_year), foods, festivals, traditions, landmarks
- Migration `0002_history_culture`
- Years-since-independence computed dynamically (never stored)
- REST API: `/{id}/history`, `/{id}/independence`, `/{id}/food` (category/limit), `/{id}/culture`, `/{id}/festivals`, `/{id}/traditions`, `/{id}/landmarks` (type/unesco filter)
- Seed: `data/processed/history_culture_seed.json` + `scripts/ingest/ingest_history_culture.py`
- Tests: dynamic year calculation, timeline ordering (BCE first), food filters, popularity validation

## Phase 2 Status — Country Database (COMPLETE)
- Normalized schema: countries, country_borders, country_regions, country_mountains/rivers/lakes, populations, cities, languages, country_languages, climates, sources, data_updates
- Alembic migration `0001_country_database`
- Repositories + services (Country, Population, Climate)
- REST API: `GET /api/v1/countries`, `/search`, `/{id}`, `/geography`, `/neighbors`, `/population`, `/languages`, `/climate`
- Validation rules (section 38) + unknown-country suggestions (section 37)
- Repeatable seed ingestion: `PYTHONPATH=backend python scripts/ingest/ingest_countries.py`
- Tests: validators, repositories, API

## Phase 1 Status — Project Foundation (COMPLETE)
- Repository structure (backend / frontend / data / scripts / docs)
- FastAPI backend skeleton with health endpoint
- Configuration management (pydantic-settings, `.env`)
- Logging setup
- Database layer (SQLAlchemy, SQLite default, PostgreSQL-ready)
- AI abstraction layer stubs (`LLMProvider`, `EmbeddingProvider`)
- Alembic migrations scaffold
- Tests (health endpoint)
- docker-compose
- Frontend scaffold (Vite + React, to be built in Phase 10)

## Quick Start

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
uvicorn app.main:app --reload
```

Health check: http://localhost:8000/api/v1/health
API docs: http://localhost:8000/docs

## Run Tests

```bash
cd backend
pytest -v
```

## Roadmap
Phases 2-12 per the master assignment: country DB -> history/culture -> economy/infrastructure -> people/movies -> chatbot -> RAG -> current events -> comparison -> frontend -> testing/evaluation -> deployment.
