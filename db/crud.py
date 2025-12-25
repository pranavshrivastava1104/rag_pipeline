from __future__ import annotations

import datetime as dt
from typing import Optional, List

from sqlalchemy.orm import Session
from sqlalchemy import select, delete

from db.models import Document, Chunk, Conversation, Message


# -------- Documents --------
def create_document(db: Session, *, filename: str, doc_type: str, text: str) -> Document:
    doc = Document(filename=filename, doc_type=doc_type, text=text, uploaded_at=dt.datetime.utcnow())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def get_document(db: Session, document_id: int) -> Optional[Document]:
    return db.get(Document, document_id)


def list_documents(db: Session, limit: int = 50) -> List[Document]:
    stmt = select(Document).order_by(Document.uploaded_at.desc()).limit(limit)
    return list(db.execute(stmt).scalars())


# -------- Chunks --------
def add_chunks(db: Session, chunks: List[Chunk]) -> None:
    db.add_all(chunks)
    db.commit()


def list_chunks_for_document(db: Session, document_id: int) -> List[Chunk]:
    stmt = select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.chunk_index.asc())
    return list(db.execute(stmt).scalars())


# -------- Conversations / Messages --------
def create_conversation(db: Session, *, document_id: int) -> Conversation:
    conv = Conversation(document_id=document_id, started_at=dt.datetime.utcnow())
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
    return db.get(Conversation, conversation_id)


def add_message(db: Session, *, conversation_id: int, sender: str, text: str) -> Message:
    msg = Message(conversation_id=conversation_id, sender=sender, text=text, timestamp=dt.datetime.utcnow())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def list_conversations(db: Session, document_id: Optional[int] = None, limit: int = 100) -> List[Conversation]:
    stmt = select(Conversation).order_by(Conversation.started_at.desc()).limit(limit)
    if document_id is not None:
        stmt = stmt.where(Conversation.document_id == document_id)
    return list(db.execute(stmt).scalars())


def list_messages(db: Session, conversation_id: int) -> List[Message]:
    stmt = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.timestamp.asc())
    return list(db.execute(stmt).scalars())


def delete_conversation(db: Session, conversation_id: int) -> bool:
    conv = get_conversation(db, conversation_id)
    if not conv:
        return False
    db.delete(conv)
    db.commit()
    return True


def delete_conversations_by_document(db: Session, document_id: int) -> int:
    # Load all conversations for the doc, delete them (cascade to messages)
    stmt = select(Conversation).where(Conversation.document_id == document_id)
    convs = list(db.execute(stmt).scalars())
    for c in convs:
        db.delete(c)
    db.commit()
    return len(convs)
