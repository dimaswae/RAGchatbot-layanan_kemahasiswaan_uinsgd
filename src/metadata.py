"""Filename-derived document metadata helpers (KB-04)."""

from __future__ import annotations

import re
from pathlib import Path

_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_SECTION_RE = re.compile(r"^(?:BAB|Pasal)\b")


def extract_document_id(stem: str) -> str:
    """Return the `D###` style prefix before `" - "`, else the trimmed stem."""
    return stem.split(" - ", 1)[0].strip()


def extract_year(text: str) -> str:
    """Return the first 4-digit 19xx/20xx year in `text`, else `"unknown"`."""
    match = _YEAR_RE.search(text)
    return match.group(0) if match else "unknown"


def detect_section(text: str) -> str:
    """Return the last BAB/Pasal heading line in `text`, else `""`."""
    section = ""
    for line in text.splitlines():
        stripped = " ".join(line.split())
        if _SECTION_RE.match(stripped):
            section = stripped
    return section


def build_metadata(path: Path, page: int, section: str = "") -> dict:
    """Build the six-key metadata record for a page of `path`."""
    path = Path(path)
    return {
        "document_id": extract_document_id(path.stem),
        "source": path.name,
        "category": path.parent.name,
        "year": extract_year(path.stem),
        "page": int(page),
        "section": section,
    }
