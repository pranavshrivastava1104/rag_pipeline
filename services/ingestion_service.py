from __future__ import annotations

from typing import Tuple, List

from sqlalchemy.orm import Session

from config import (
    CHROMA_COLLECTION,
    CHROMA_PATH,
    EMBEDDING_MODEL_NAME,
    CHUNK_MAX_TOKENS,
    CHUNK_OVERLAP_TOKENS,
    ENABLE_OCR_FALLBACK,
)
from db import crud
from db.models import Chunk
from utils import extractors
from utils.chunking import chunk_text
from utils.embeddings import embed_texts
from utils.vector_store import add_chunks as chroma_add_chunks


def _get_tokenizer():
    """
    Tokenizer used for token-aware chunking.
    Uses the embedding model's tokenizer for consistent sizing.
    """
    from functools import lru_cache
    from transformers import AutoTokenizer

    @lru_cache(maxsize=1)
    def _cached():
        return AutoTokenizer.from_pretrained(EMBEDDING_MODEL_NAME)

    return _cached()


def ingest_document(db: Session, *, filename: str, file_bytes: bytes) -> int:
    """
    End-to-end ingestion:
    - extract text from PDF/DOCX
    - store document metadata + raw text in SQL
    - chunk text (sentence-aware, token-bounded with overlap)
    - embed chunks with open-source embedding model
    - store embeddings + chunk text + metadata in Chroma (persistent)
    - store chunk registry in SQL for auditing
    """
    ext = filename.lower().split(".")[-1]
    if ext not in {"pdf", "docx"}:
        raise ValueError("Only PDF and DOCX files are supported.")

    if ext == "pdf":
        text = extractors.extract_text_from_pdf(file_bytes, enable_ocr_fallback=ENABLE_OCR_FALLBACK)
    else:
        text = extractors.extract_text_from_docx(file_bytes)

    if not text or len(text) < 20:
        raise ValueError("Could not extract enough text from the document.")

    doc = crud.create_document(db, filename=filename, doc_type=ext, text=text)

    tokenizer = _get_tokenizer()
    chunks = chunk_text(
        text,
        tokenizer=tokenizer,
        max_tokens=CHUNK_MAX_TOKENS,
        overlap_tokens=CHUNK_OVERLAP_TOKENS,
    )

    if not chunks:
        raise ValueError("Chunking produced no chunks.")

    chunk_ids: List[str] = []
    chunk_texts: List[str] = []
    metadatas: List[dict] = []
    chunk_rows: List[Chunk] = []

    for ch in chunks:
        cid = f"doc_{doc.id}_chunk_{ch.index:04d}"
        chunk_ids.append(cid)
        chunk_texts.append(ch.text)
        metadatas.append(
            {
                "document_id": str(doc.id),
                "chunk_index": int(ch.index),
                "filename": filename,
            }
        )
        chunk_rows.append(Chunk(id=cid, document_id=doc.id, chunk_index=ch.index, text=ch.text))

    # embeddings: L2-normalized vectors
    embeddings = embed_texts(EMBEDDING_MODEL_NAME, chunk_texts).tolist()

    # store in Chroma with explicit embeddings
    chroma_add_chunks(
        persist_path=str(CHROMA_PATH),
        collection_name=CHROMA_COLLECTION,
        ids=chunk_ids,
        texts=chunk_texts,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    # store chunk registry in SQL
    crud.add_chunks(db, chunk_rows)

    return doc.id
