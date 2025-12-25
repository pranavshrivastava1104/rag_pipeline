from __future__ import annotations

from typing import Optional, Dict, Any, List, Tuple

from sqlalchemy.orm import Session

from config import CHROMA_COLLECTION, CHROMA_PATH, TOP_K
from db import crud
from services.llm_service import generate_answer, summarize_text
from utils.vector_store import query_chunks


def answer_question(
    db: Session,
    *,
    document_id: int,
    question: str,
    conversation_id: Optional[int] = None,
) -> Dict[str, Any]:
    doc = crud.get_document(db, document_id)
    if not doc:
        raise ValueError("document_id not found")

    # Retrieve relevant chunks only within this document
    retrieved = query_chunks(
        persist_path=str(CHROMA_PATH),
        collection_name=CHROMA_COLLECTION,
        query_text=question,
        n_results=TOP_K,
        where={"document_id": str(document_id)},
    )

    # Build context with explicit chunk labels for traceability
    context_chunks: List[str] = []
    sources: List[Dict[str, Any]] = []
    for r in retrieved:
        chunk_index = r.metadata.get("chunk_index")
        labeled_text = f"[chunk {chunk_index}] {r.text}"
        context_chunks.append(labeled_text)
        sources.append(
            {
                "chunk_id": r.id,
                "chunk_index": chunk_index,
                "text": r.text,
                "score": r.score,
            }
        )

    answer = generate_answer(question=question, context_chunks=context_chunks)

    # Conversation persistence (SQL)
    if conversation_id is None:
        conv = crud.create_conversation(db, document_id=document_id)
        conversation_id = conv.id
    else:
        conv = crud.get_conversation(db, conversation_id)
        if not conv or conv.document_id != document_id:
            raise ValueError("conversation_id not found for this document_id")

    crud.add_message(db, conversation_id=conversation_id, sender="user", text=question)
    crud.add_message(db, conversation_id=conversation_id, sender="assistant", text=answer)

    return {
        "conversation_id": conversation_id,
        "answer": answer,
        "sources": sources,
    }


def summarize_document(db: Session, *, document_id: int) -> Dict[str, Any]:
    doc = crud.get_document(db, document_id)
    if not doc:
        raise ValueError("document_id not found")

    summary = summarize_text(text=doc.text)
    return {"document_id": document_id, "summary": summary}
