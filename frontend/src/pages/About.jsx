export default function About() {
  return (
    <>
      <h1 className="page-title">About this project</h1>
      <p className="page-sub">
        A hybrid geography intelligence system: structured SQL databases, RAG over a curated
        knowledge base, a rule-based NLU pipeline, current-events tracking, and a comparison
        engine - with strict source and year attribution for every statistic.
      </p>
      <div className="grid cols-2">
        <div className="card">
          <h3>Architecture</h3>
          <div className="sub">
            Natural-language question → intent detection + entity extraction → query planner →
            (SQL | RAG | current events) → validation → grounded answer with sources and dates.
          </div>
        </div>
        <div className="card">
          <h3>Hallucination prevention</h3>
          <div className="sub">
            The LLM layer only renders facts retrieved from the database or cited knowledge-base
            chunks. Missing data is always reported as unavailable - never invented.
          </div>
        </div>
        <div className="card">
          <h3>Data provenance</h3>
          <div className="sub">
            Every statistic carries a reference year and source (statistical offices, IMF,
            World Bank, UNESCO, established news). Exchange rates always carry their date.
          </div>
        </div>
        <div className="card">
          <h3>Running locally</h3>
          <div className="sub" style={{ whiteSpace: 'pre-wrap' }}>
{`cd backend && uvicorn app.main:app --reload
cd frontend && npm install && npm run dev`}
          </div>
        </div>
      </div>
    </>
  )
}
