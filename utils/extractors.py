from __future__ import annotations

import io
from typing import Optional

from utils.text_cleaning import clean_text


def extract_text_from_docx(file_bytes: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(file_bytes))
    text = "\n".join(p.text for p in doc.paragraphs if p.text)
    return clean_text(text)


def extract_text_from_pdf(file_bytes: bytes, *, enable_ocr_fallback: bool = False) -> str:
    """
    Extract text from PDF using PyMuPDF (fitz).
    If enable_ocr_fallback=True and extracted text looks empty, try OCR per page.

    OCR requires:
    - pytesseract
    - pillow
    - system Tesseract binary installed
    """
    import fitz  # PyMuPDF

    with fitz.open(stream=file_bytes, filetype="pdf") as pdf:
        parts = []
        for page in pdf:
            parts.append(page.get_text("text"))
        text = clean_text("\n".join(parts))

        if text and len(text) > 50:
            return text

        if not enable_ocr_fallback:
            return text

        # OCR fallback
        try:
            import pytesseract
            from PIL import Image
        except Exception:
            # OCR libs not available; return what we have
            return text

        ocr_parts = []
        for page in pdf:
            pix = page.get_pixmap(dpi=200)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ocr_parts.append(pytesseract.image_to_string(img))

        return clean_text("\n".join(ocr_parts))
