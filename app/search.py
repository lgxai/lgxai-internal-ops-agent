"""ChromaDB search helpers shared by all tools."""
from pathlib import Path
import chromadb

DB_PATH = Path(__file__).parent.parent / "data" / "chroma_db"
_client = None
_jobs_col = None
_kb_col = None


def _get_collections():
    global _client, _jobs_col, _kb_col
    if _client is None:
        _client = chromadb.PersistentClient(path=str(DB_PATH))
        _jobs_col = _client.get_collection("job_history")
        _kb_col = _client.get_collection("knowledge_base")
    return _jobs_col, _kb_col


def search_jobs(query: str, top_k: int = 5) -> list[dict]:
    jobs_col, _ = _get_collections()
    results = jobs_col.query(query_texts=[query], n_results=top_k)
    out = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        out.append({
            "deal_id": meta["deal_id"],
            "deal_name": meta["deal_name"],
            "snippet": doc[:400],
            "relevance_score": round(1 - dist, 3),
        })
    return out


def search_kb(query: str, top_k: int = 5) -> list[dict]:
    _, kb_col = _get_collections()
    results = kb_col.query(query_texts=[query], n_results=top_k)
    out = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        out.append({
            "source": meta["source"],
            "text": doc[:600],
            "relevance_score": round(1 - dist, 3),
        })
    return out
