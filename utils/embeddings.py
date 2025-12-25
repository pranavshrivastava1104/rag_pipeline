from __future__ import annotations

from functools import lru_cache
from typing import List

import numpy as np


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_name)
    return model


def embed_texts(model_name: str, texts: List[str]) -> np.ndarray:
    """
    Returns L2-normalized embeddings for cosine similarity search.
    """
    model = get_embedding_model(model_name)
    emb = model.encode(texts, convert_to_numpy=True, show_progress_bar=False, normalize_embeddings=True)
    return emb
