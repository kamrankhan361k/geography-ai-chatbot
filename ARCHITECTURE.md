# Architecture

See master assignment. Phase 1 establishes the clean backend layout:

```
backend/app/
├── api/          # REST routers
├── core/         # config, logging, security
├── database/     # engine, session, Base
├── models/       # ORM models (Phase 2+)
├── schemas/      # Pydantic schemas (Phase 2+)
├── repositories/ # data access (Phase 2+)
├── services/     # business logic (Phase 2+)
├── ai/           # intent/entity/LLM providers
├── rag/          # ingestion, chunking, retrieval (Phase 7+)
├── ingestion/    # data pipelines (Phase 2+)
├── validators/   # data validation rules
└── utils/
```

Planned data flow: Chat API -> Intent Detection -> Query Planner -> (SQL | RAG | Current Events) -> Validation -> LLM Response Generation with sources + dates.
