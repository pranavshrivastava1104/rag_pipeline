from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional


_SENT_SPLIT_RE = re.compile(r"(?<=[\.\!\?])\s+")


def split_into_sentences(text: str) -> List[str]:
    text = text.strip()
    if not text:
        return []
    # Simple sentence splitting. For production, consider spaCy/NLTK.
    sents = _SENT_SPLIT_RE.split(text)
    # Cleanup empty artifacts
    return [s.strip() for s in sents if s and s.strip()]


@dataclass(frozen=True)
class Chunk:
    index: int
    text: str
    token_count: int


def _count_tokens(tokenizer, text: str) -> int:
    if tokenizer is None:
        # approximate: 1 token ~ 0.75 words (rough). We'll use words as fallback.
        return max(1, len(text.split()))
    return len(tokenizer.encode(text, add_special_tokens=False))


def chunk_text(
    text: str,
    *,
    tokenizer=None,
    max_tokens: int = 800,
    overlap_tokens: int = 120,
) -> List[Chunk]:
    """
    Sentence-aware chunking:
    - Accumulate sentences until max_tokens is reached
    - Create overlap between chunks for context continuity
    """
    sentences = split_into_sentences(text)
    if not sentences:
        return []

    chunks: List[Chunk] = []
    cur_sents: List[str] = []
    cur_tokens = 0
    idx = 0

    def flush():
        nonlocal idx, cur_sents, cur_tokens
        if not cur_sents:
            return
        chunk_text_val = " ".join(cur_sents).strip()
        chunks.append(Chunk(index=idx, text=chunk_text_val, token_count=cur_tokens))
        idx += 1

        # build overlap: keep tail sentences until we reach overlap_tokens
        if overlap_tokens <= 0:
            cur_sents = []
            cur_tokens = 0
            return

        tail_sents: List[str] = []
        tail_tokens = 0
        # iterate from end
        for s in reversed(cur_sents):
            s_tokens = _count_tokens(tokenizer, s)
            if tail_tokens + s_tokens > overlap_tokens and tail_sents:
                break
            tail_sents.append(s)
            tail_tokens += s_tokens
            if tail_tokens >= overlap_tokens:
                break
        tail_sents.reverse()
        cur_sents = tail_sents
        cur_tokens = tail_tokens

    for s in sentences:
        s_tokens = _count_tokens(tokenizer, s)

        # If one sentence is longer than max, hard-split it
        if s_tokens > max_tokens:
            # flush current first
            flush()
            # hard split the long sentence into word windows
            words = s.split()
            start = 0
            while start < len(words):
                window = words[start : start + max_tokens]
                w_text = " ".join(window)
                w_tokens = _count_tokens(tokenizer, w_text)
                chunks.append(Chunk(index=idx, text=w_text, token_count=w_tokens))
                idx += 1
                start += max(1, max_tokens - overlap_tokens)
            cur_sents = []
            cur_tokens = 0
            continue

        if cur_tokens + s_tokens <= max_tokens:
            cur_sents.append(s)
            cur_tokens += s_tokens
        else:
            flush()
            cur_sents.append(s)
            cur_tokens += s_tokens

    flush()
    return chunks
