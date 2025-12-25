from __future__ import annotations

import datetime as dt

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Index,
)
from sqlalchemy.orm import relationship

from db.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    doc_type = Column(String, nullable=False)  # "pdf" | "docx"
    uploaded_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    # raw extracted text (can be large; acceptable for local assignment)
    text = Column(Text, nullable=False)

    # relationships
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="document", cascade="all, delete-orphan")


class Chunk(Base):
    """
    A lightweight registry of chunks added to the vector DB.
    Chroma stores the actual text + metadata; this table helps auditing and re-indexing.
    """
    __tablename__ = "chunks"

    id = Column(String, primary_key=True)  # e.g. "doc_12_chunk_0003"
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)

    document = relationship("Document", back_populates="chunks")

    __table_args__ = (
        Index("ix_chunks_doc_chunk_index", "document_id", "chunk_index", unique=True),
    )


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False)
    started_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    document = relationship("Document", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), index=True, nullable=False)
    sender = Column(String, nullable=False)  # "user" | "assistant"
    text = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    conversation = relationship("Conversation", back_populates="messages")

    __table_args__ = (
        Index("ix_messages_conv_time", "conversation_id", "timestamp"),
    )
