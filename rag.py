import os
import chromadb

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "chroma_db")
COLLECTION_NAME = "stoic_texts"

_collection = None


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = client.get_or_create_collection(COLLECTION_NAME)
    return _collection


def retrieve(query: str, n_results: int = 4) -> list[dict]:
    col = _get_collection()
    count = col.count()
    if count == 0:
        return []

    results = col.query(
        query_texts=[query],
        n_results=min(n_results, count),
    )

    passages = []
    for i, doc in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i]
        passages.append({
            "text": doc,
            "author": meta.get("author", "Unknown"),
            "work": meta.get("work", "Unknown"),
        })
    return passages


def list_sources() -> list[dict]:
    col = _get_collection()
    if col.count() == 0:
        return []

    all_meta = col.get(include=["metadatas"])["metadatas"]
    seen: set[tuple] = set()
    sources = []
    for meta in all_meta:
        key = (meta.get("author"), meta.get("work"))
        if key not in seen:
            seen.add(key)
            sources.append({"author": meta.get("author", ""), "work": meta.get("work", "")})

    return sorted(sources, key=lambda x: x["author"])
