from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """
    Basic cleanup:
    - Normalize newlines/spaces
    - Remove excessive blank lines
    """
    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse multiple spaces/tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Trim spaces around newlines
    text = re.sub(r" *\n *", "\n", text)

    # Collapse 3+ newlines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
