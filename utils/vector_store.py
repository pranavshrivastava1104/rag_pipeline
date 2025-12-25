from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb


@dataclass
class RetrievedChunk:
    id: str
    text: str
    metadata: Dict[str, Any]
    score: float  # distance (smaller is better in default Chroma config)


@lru_cache(maxsize=1)
def get_chroma_client(persist_path: str):
    Path(persist_path).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=persist_path)


def get_or_create_collection(persist_path: str, collection_name: str):
    client = get_chroma_client(persist_path)
    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception:
        try:
            return client.get_collection(name=collection_name)
        except Exception:
            return client.create_collection(name=collection_name)


def add_chunks(
    *,
    persist_path: str,
    collection_name: str,
    ids: List[str],
    texts: List[str],
    metadatas: List[Dict[str, Any]],
    embeddings: Optional[List[List[float]]] = None,
) -> None:
    col = get_or_create_collection(persist_path, collection_name)
    kwargs = {"ids": ids, "documents": texts, "metadatas": metadatas}
    if embeddings is not None:
        kwargs["embeddings"] = embeddings
    col.add(**kwargs)


def query_chunks(
    *,
    persist_path: str,
    collection_name: str,
    query_text: str,
    n_results: int,
    where: Optional[Dict[str, Any]] = None,
) -> List[RetrievedChunk]:
    col = get_or_create_collection(persist_path, collection_name)
    kwargs = {"query_texts": [query_text], "n_results": n_results}
    if where:
        kwargs["where"] = where
    res = col.query(**kwargs)

    ids = res.get("ids", [[]])[0]
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0]

    chunks: List[RetrievedChunk] = []
    for cid, doc, meta, dist in zip(ids, docs, metas, dists):
        chunks.append(RetrievedChunk(id=cid, text=doc, metadata=meta or {}, score=float(dist)))
    return chunks
