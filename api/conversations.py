from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from db.database import get_db
from services.conversation_service import (
    list_conversations as svc_list_conversations,
    get_messages as svc_get_messages,
    delete_conversation as svc_delete_conversation,
    delete_by_document as svc_delete_by_document,
)

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("")
def list_conversations(document_id: Optional[int] = None, db: Session = Depends(get_db)):
    return svc_list_conversations(db, document_id=document_id)


@router.get("/{conversation_id}")
def get_conversation_messages(conversation_id: int, db: Session = Depends(get_db)):
    msgs = svc_get_messages(db, conversation_id=conversation_id)
    if msgs is None:
        raise HTTPException(status_code=404, detail="conversation_id not found")
    return {"conversation_id": conversation_id, "messages": msgs}


@router.delete("/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    ok = svc_delete_conversation(db, conversation_id=conversation_id)
    if not ok:
        raise HTTPException(status_code=404, detail="conversation_id not found")
    return {"deleted": True, "conversation_id": conversation_id}


@router.delete("")
def delete_conversations_by_document(document_id: int = Query(...), db: Session = Depends(get_db)):
    deleted_count = svc_delete_by_document(db, document_id=document_id)
    return {"deleted": True, "document_id": document_id, "deleted_conversations": deleted_count}
