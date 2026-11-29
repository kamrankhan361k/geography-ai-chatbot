#!/usr/bin/env python
"""Phase 7 ingestion: load knowledge_base/**/*.md documents into the RAG
vector store (clean -> chunk -> embed -> persist).

Usage (from repository root):
    PYTHONPATH=backend python scripts/ingest/ingest_knowledge_base.py [--database-url sqlite:///./geography.db]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.ai.embeddings.local import LocalEmbedding  # noqa: E402
from app.rag.vector_store import SQLVectorStore  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest knowledge base documents into the vector store")
    parser.add_argument("--database-url", default="sqlite:///./geography.db")
    args = parser.parse_args()

    kb_root = Path(__file__).resolve().parents[2] / "knowledge_base"
    engine = create_engine(args.database_url)
    from app.database.session import Base
    import app.models  # noqa: F401
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    md_files = sorted(kb_root.rglob("*.md"))
    if not md_files:
        print("No .md documents found in knowledge_base/")
        return 1

    total_chunks = 0
    with Session() as db:
        store = SQLVectorStore(db, LocalEmbedding())
        for path in md_files:
            category = path.relative_to(kb_root).parts[0]
            title = path.stem.replace("_", " ").title()
            content = path.read_text(encoding="utf-8")
            n = store.add_document(
                title=title, content=content, category=category,
                source="project knowledge base", file_path=str(path.relative_to(kb_root)),
            )
            total_chunks += n
            print(f"  {path.relative_to(kb_root)} -> {n} chunks")
        db.commit()

    print(f"Ingested {len(md_files)} documents, {total_chunks} chunks total.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
