from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from services.rag_service import summarize_document

router = APIRouter(prefix="/api", tags=["summary"])


@router.get("/summary/{document_id}")
def document_summary(document_id: int, db: Session = Depends(get_db)):
    try:
        return summarize_document(db, document_id=document_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {e}")
