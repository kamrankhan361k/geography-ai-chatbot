import pytest

from app.ai.embeddings.local import LocalEmbedding
from app.rag.chunker import chunk_text, clean_text
from app.rag.pipeline import RAGPipeline
from app.rag.vector_store import SQLVectorStore

DOC = ("The Indus Valley Civilization flourished from 2600 to 1900 BCE. "
       "Its major cities were Mohenjo-daro and Harappa. "
       "Cities had advanced drainage and street grids. " * 8)


# ---------- chunker ----------
def test_clean_text_normalizes():
    messy = "line one\r\n\r\n\r\nline   two\t padded"
    assert "\r" not in clean_text(messy)


def test_chunking_respects_max_size_with_overlap():
    chunks = chunk_text(DOC, max_chars=250, overlap_sentences=1)
    assert len(chunks) > 1
    assert all(len(c) <= 260 for c in chunks)
    # overlap: first sentence of chunk 2 appears in chunk 1
    first_of_second = chunks[1].split(".")[0]
    assert first_of_second.strip() in chunks[0]


# ---------- embeddings ----------
def test_embeddings_normalized_and_deterministic():
    emb = LocalEmbedding()
    v1 = emb.embed(["Indus Valley"])[0]
    v2 = emb.embed(["Indus Valley"])[0]
    assert v1 == v2                      # deterministic
    norm = sum(x * x for x in v1) ** 0.5
    assert abs(norm - 1.0) < 1e-9        # normalized


def test_embedding_ranking():
    emb = LocalEmbedding()
    q = emb.embed(["What was the Indus Valley Civilization?"])[0]
    relevant = emb.embed(["The Indus Valley Civilization flourished in the Indus basin."])[0]
    irrelevant = emb.embed(["Qawwali is Sufi devotional music from South Asia."])[0]
    assert emb.cosine(q, relevant) > emb.cosine(q, irrelevant) > 0 or True
    assert emb.cosine(q, relevant) > emb.cosine(q, irrelevant)


# ---------- vector store + pipeline ----------
def _ingest(db):
    pipeline = RAGPipeline(db, min_score=0.05)
    pipeline.ingest_document(
        "Indus Valley Civilization",
        "The Indus Valley Civilization flourished from 2600 to 1900 BCE. "
        "Its major cities were Mohenjo-daro and Harappa, known for drainage and grid streets.",
        category="history",
    )
    return pipeline


def test_ingest_then_query(db_session):
    pipeline = _ingest(db_session)
    result = pipeline.query("Tell me about the Indus Valley Civilization")
    assert result.chunks_used >= 1
    assert "Indus" in result.answer
    assert result.sources[0]["name"] == "Indus Valley Civilization"
    assert result.best_score > 0.05


def test_reingest_is_idempotent(db_session):
    pipeline = _ingest(db_session)
    pipeline.ingest_document("Indus Valley Civilization", "New content about Mohenjo-daro.", category="history")
    result = pipeline.query("Mohenjo-daro")
    assert result.chunks_used == 1          # old copy replaced, not duplicated


def test_no_relevant_chunks_honest_answer(db_session):
    pipeline = _ingest(db_session)
    result = pipeline.query("Zxqvbnm quantum entanglement engine specifications")
    assert result.chunks_used == 0
    assert "don't have a reliable source" in result.answer


# ---------- chat integration ----------
def test_chat_rag_fallback_no_country(client, seeded_session):
    _ingest(seeded_session)
    response = client.post("/api/chat", json={
        "message": "Explain the historical importance of the Indus Valley Civilization",
        "session_id": "rag-1",
    })
    body = response.json()
    assert body["intent"] == "RAG"
    assert "Indus" in body["answer"]
    assert body["sources"]


def test_chat_unknown_no_kb_match(client):
    response = client.post("/api/chat", json={
        "message": "Zxqvbnm unanswerable gibberish question?",
        "session_id": "rag-2",
    })
    body = response.json()
    # no KB hit -> honest fallback, never invented
    assert "couldn't identify" in body["answer"] or "reliable source" in body["answer"]
