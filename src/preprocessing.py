"""Pure text cleaning for extracted PDF pages (no PDF/OCR imports)."""

from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """De-hyphenate wraps, drop soft hyphens, and normalize whitespace."""
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
