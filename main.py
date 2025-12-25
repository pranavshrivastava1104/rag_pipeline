from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db
from api.documents import router as documents_router
from api.qa import router as qa_router
from api.summary import router as summary_router
from api.conversations import router as conversations_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("rag_project")

app = FastAPI(
    title="RAG Document Q&A System",
    version="1.0.0",
    description="RAG pipeline for document Q&A and summarization (PDF/DOCX) with Chroma + SQLite + open-source models.",
)

# If you connect a frontend later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()
    logger.info("Database initialized.")


@app.get("/")
def health():
    return {"status": "ok", "docs": "/docs"}


# Routers
app.include_router(documents_router)
app.include_router(qa_router)
app.include_router(summary_router)
app.include_router(conversations_router)
