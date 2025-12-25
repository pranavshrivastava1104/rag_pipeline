"""
Central configuration for the RAG project.

All values can be overridden with environment variables.
"""
from __future__ import annotations

import os
from pathlib import Path

# Project directories (relative to project root)
PROJECT_ROOT = Path(__file__).resolve().parent
DB_DIR = PROJECT_ROOT / "db"
DB_DIR.mkdir(exist_ok=True)

SQLITE_PATH = Path(os.getenv("RAG_SQLITE_PATH", str(DB_DIR / "rag.db")))
CHROMA_PATH = Path(os.getenv("RAG_CHROMA_PATH", str(DB_DIR / "chroma_data")))
CHROMA_COLLECTION = os.getenv("RAG_CHROMA_COLLECTION", "documents")

# Models (open-source)
EMBEDDING_MODEL_NAME = os.getenv("RAG_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# A small open-source instruction model that runs on CPU.
# You can swap to something larger (e.g. mistralai/Mistral-7B-Instruct-v0.2) if you have GPU/VRAM.
LLM_MODEL_NAME = os.getenv("RAG_LLM_MODEL", "google/flan-t5-base")

# Chunking parameters (from plan)
CHUNK_MAX_TOKENS = int(os.getenv("RAG_CHUNK_MAX_TOKENS", "800"))
CHUNK_OVERLAP_TOKENS = int(os.getenv("RAG_CHUNK_OVERLAP_TOKENS", "120"))  # ~15%

# Retrieval
TOP_K = int(os.getenv("RAG_TOP_K", "5"))

# LLM generation
LLM_MAX_NEW_TOKENS = int(os.getenv("RAG_LLM_MAX_NEW_TOKENS", "256"))
LLM_TEMPERATURE = float(os.getenv("RAG_LLM_TEMPERATURE", "0.0"))

# OCR (optional)
ENABLE_OCR_FALLBACK = os.getenv("RAG_ENABLE_OCR", "false").lower() in {"1", "true", "yes"}

# Limits
MAX_UPLOAD_MB = int(os.getenv("RAG_MAX_UPLOAD_MB", "25"))
