from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from db import crud


def list_conversations(db: Session, *, document_id: Optional[int] = None) -> List[Dict[str, Any]]:
    convs = crud.list_conversations(db, document_id=document_id)
    out: List[Dict[str, Any]] = []
    for c in convs:
        msgs = crud.list_messages(db, c.id)
        last_msg = msgs[-1].text[:200] if msgs else ""
        out.append(
            {
                "conversation_id": c.id,
                "document_id": c.document_id,
                "started_at": c.started_at.isoformat(),
                "message_count": len(msgs),
                "last_message_preview": last_msg,
            }
        )
    return out


def get_messages(db: Session, *, conversation_id: int) -> List[Dict[str, Any]]:
    msgs = crud.list_messages(db, conversation_id)
    return [
        {
            "message_id": m.id,
            "sender": m.sender,
            "text": m.text,
            "timestamp": m.timestamp.isoformat(),
        }
        for m in msgs
    ]


def delete_conversation(db: Session, *, conversation_id: int) -> bool:
    return crud.delete_conversation(db, conversation_id)


def delete_by_document(db: Session, *, document_id: int) -> int:
    return crud.delete_conversations_by_document(db, document_id)
