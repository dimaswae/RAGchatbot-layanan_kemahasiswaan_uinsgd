"""Pure text cleaning for extracted PDF pages (no PDF/OCR imports)."""

from __future__ import annotations

import re


_PAGE_NUMBER_RE = re.compile(r"^\d{1,4}$")


def clean_text(text: str) -> str:
    """De-hyphenate wraps, drop soft hyphens, page-number lines, and normalize whitespace."""
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
    text = text.replace("\u00ad", "")
    text = "\n".join(
        line for line in text.splitlines() if not _PAGE_NUMBER_RE.match(line.strip())
    )
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
