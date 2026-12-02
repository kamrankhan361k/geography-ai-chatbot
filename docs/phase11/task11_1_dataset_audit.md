# Task 11.1 — Dataset and ingestion audit

## Inputs and ingestion

The repository contains processed JSON datasets under `data/processed/`, Markdown knowledge-base content under `knowledge_base/`, and ingestion entry points under `scripts/ingest/`. The processed seed families cover country basics and sources, culture/history, economy/infrastructure, people/media, current events, and RAG documents. The raw external-data area had no source files at audit time.

The seed content has been ingested into the active SQLite database. Counts observed there include 8 countries, 8 population/economy/climate records, 52 people, 30 movies, 15 TV shows, 9 current events, 7 knowledge documents, and 14 chunks. The `cities` table had zero rows.

## Coverage and limitations

- The country dataset covers eight countries: Pakistan, Turkey, China, India, Germany, Japan, Switzerland, and Brazil. It is not a global country dataset.
- The country seed includes 12 source entries and four listed border records. Other processed seeds refer to the same eight-country scope.
- Current events contain nine entries and should be treated as curated/demo data; this audit did not verify a live news ingestion source or freshness pipeline.
- Knowledge-base content includes seven documents; the database contains 14 document chunks.
- Cities have a model/table but were not seeded in the observed database.
- The raw-data directory was empty, so source acquisition and reproducibility from raw inputs were not demonstrated.
- Record counts establish that seed content exists, not that every statistic is current, independently verified, or complete.

## Ingestion readiness

The ingestion scripts provide a repeatable starting point, but the audit did not certify idempotency, source attribution completeness, or rollback behavior for every script. Before expanding coverage, verify that each ingestion is safe to rerun, report rejected/updated records explicitly, and preserve dataset provenance and retrieval timestamps consistently with the database model.

## Recommendation

Keep the current dataset labeled as a limited demonstration. Before describing the project as a global geography reference or live-current-events product, define the expected geographic coverage, data sources and licensing, update schedule, freshness indicators, and validation rules.
