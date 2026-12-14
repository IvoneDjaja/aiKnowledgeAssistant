import re

from langchain_core.vectorstores import InMemoryVectorStore

from .config import FETCH_K, INDEX_PATH, TOP_K
from .ingest import get_embeddings

_store = None


def _get_store():
    global _store
    if _store is None:
        if not INDEX_PATH.exists():
            raise SystemExit("No index found. Run: python -m kb_assistant.ingest")
        _store = InMemoryVectorStore.load(str(INDEX_PATH), embedding=get_embeddings())
    return _store


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def retrieve(question: str, allowed_categories: set[str] | None = None):
    """Hybrid retrieval: vector search, filtered by status/access, reranked with
    a keyword-overlap boost (helps product names). Returns [(doc, score)]."""
    hits = _get_store().similarity_search_with_score(question, k=FETCH_K * 3)
    q_tokens = _tokens(question)
    ranked = []
    for doc, score in hits:
        meta = doc.metadata
        if meta.get("status") != "approved":
            continue
        if allowed_categories is not None and not (set(meta["categories"]) & allowed_categories):
            continue
        overlap = len(q_tokens & _tokens(doc.page_content + " " + meta["title"]))
        boost = 0.15 * overlap / max(len(q_tokens), 1)
        ranked.append((doc, float(score), float(score) + boost))
    ranked.sort(key=lambda r: r[2], reverse=True)
    return [(d, s) for d, s, _ in ranked[:TOP_K]]
