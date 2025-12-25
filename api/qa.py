from __future__ import annotations

from typing import Optional, List, Dict, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from db.database import get_db
from services.rag_service import answer_question

router = APIRouter(prefix="/api", tags=["qa"])


class QARequest(BaseModel):
    document_id: int = Field(..., description="ID returned by /api/documents/upload")
    question: str = Field(..., min_length=1)
    conversation_id: Optional[int] = Field(None, description="Optional: continue an existing conversation")


class SourceChunk(BaseModel):
    chunk_id: str
    chunk_index: int | None = None
    text: str
    score: float


class QAResponse(BaseModel):
    conversation_id: int
    answer: str
    sources: List[SourceChunk]


@router.post("/qa", response_model=QAResponse)
def document_qa(payload: QARequest, db: Session = Depends(get_db)):
    try:
        out = answer_question(
            db,
            document_id=payload.document_id,
            question=payload.question,
            conversation_id=payload.conversation_id,
        )
        return out
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Q&A failed: {e}")
