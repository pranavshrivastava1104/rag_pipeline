from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session

from config import MAX_UPLOAD_MB
from db.database import get_db
from db import crud
from services.ingestion_service import ingest_document

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = file.filename or "uploaded"
    ext = filename.lower().split(".")[-1]
    if ext not in {"pdf", "docx"}:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported.")

    data = await file.read()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File too large. Max {MAX_UPLOAD_MB}MB")

    try:
        doc_id = ingest_document(db, filename=filename, file_bytes=data)
        return {"document_id": doc_id, "filename": filename}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")


@router.get("")
def list_documents(db: Session = Depends(get_db), limit: int = 50):
    docs = crud.list_documents(db, limit=limit)
    return [
        {
            "document_id": d.id,
            "filename": d.filename,
            "doc_type": d.doc_type,
            "uploaded_at": d.uploaded_at.isoformat(),
        }
        for d in docs
    ]
