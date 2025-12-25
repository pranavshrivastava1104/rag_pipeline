from __future__ import annotations

import os
from typing import List, Optional
import requests

from config import LLM_MAX_NEW_TOKENS, LLM_TEMPERATURE

# Enable Ollama by setting: RAG_LLM_PROVIDER=ollama
LLM_PROVIDER = os.getenv("RAG_LLM_PROVIDER", "ollama").lower()

OLLAMA_HOST = os.getenv("RAG_OLLAMA_HOST", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("RAG_OLLAMA_MODEL", "llama3.2:3b")


def _ollama_chat(*, system: str, user: str, temperature: float, max_new_tokens: int) -> str:
    """
    Calls Ollama /api/chat (non-streaming) and returns assistant text.
    """
    url = f"{OLLAMA_HOST}/api/chat"
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "options": {
            "temperature": float(temperature),
            "num_predict": int(max_new_tokens),
        },
    }

    try:
        r = requests.post(url, json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()
        return (data.get("message", {}) or {}).get("content", "").strip()
    except requests.RequestException as e:
        raise RuntimeError(f"Ollama call failed. Is Ollama running at {OLLAMA_HOST}? Error: {e}")


def generate_answer(*, question: str, context_chunks: List[str]) -> str:
    """
    Grounded answer generation using Ollama.
    """
    system = (
        "You are a helpful assistant for document Q&A.\n"
        "RULES:\n"
        "1) Use ONLY the provided context.\n"
        "2) If answer is not in context, say: \"I don't know based on the document.\"\n"
        "3) When possible, reference chunk numbers like [chunk 3].\n"
    )

    context = "\n\n".join(context_chunks)
    user = (
        f"Context:\n{context}\n\n"
        f"Question:\n{question}\n\n"
        "Answer (grounded in context):"
    )

    if LLM_PROVIDER == "ollama":
        return _ollama_chat(
            system=system,
            user=user,
            temperature=LLM_TEMPERATURE,
            max_new_tokens=LLM_MAX_NEW_TOKENS,
        )

    # fallback (if you ever set RAG_LLM_PROVIDER=hf)
    from transformers import pipeline
    from config import LLM_MODEL_NAME

    pipe = pipeline("text2text-generation", model=LLM_MODEL_NAME, tokenizer=LLM_MODEL_NAME, device=-1)
    out = pipe(user, max_new_tokens=LLM_MAX_NEW_TOKENS, do_sample=(LLM_TEMPERATURE > 0.0), temperature=LLM_TEMPERATURE)
    return (out[0]["generated_text"] or "").strip()


def summarize_text(*, text: str) -> str:
    """
    Simple map-reduce summarization using Ollama.
    """
    # Split into manageable chunks by characters (safe for any LLM)
    chunk_size = 3500
    overlap = 400

    pieces = []
    i = 0
    while i < len(text):
        pieces.append(text[i : i + chunk_size])
        i += (chunk_size - overlap)
        if len(pieces) >= 20:  # safety cap
            break

    system = (
        "You summarize documents clearly and accurately.\n"
        "Keep it concise, preserve key requirements, steps, constraints."
    )

    partials = []
    for p in pieces:
        user = f"Summarize this text concisely:\n\n{p}\n\nSummary:"
        partials.append(
            _ollama_chat(system=system, user=user, temperature=0.0, max_new_tokens=220)
        )

    combined = "\n".join(partials)
    final_user = (
        "Combine these partial summaries into ONE final summary.\n"
        "Prefer 6-10 bullet points.\n\n"
        f"{combined}\n\nFinal Summary:"
    )
    return _ollama_chat(system=system, user=final_user, temperature=0.0, max_new_tokens=250)
