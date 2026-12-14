"""Read-only PyMuPDF discovery and per-page extraction (D-01, KB-01)."""

from __future__ import annotations

from pathlib import Path

import pymupdf

from src.metadata import build_metadata, detect_section
from src.preprocessing import clean_text

_DOCUMENT_KEYS = ("document_id", "source", "category", "year")
MIN_SCANNED_CHARS = 30


def discover_pdfs(source_dir: Path) -> list[Path]:
    """Return the PDFs under `source_dir`, recursively and sorted."""
    return sorted(Path(source_dir).rglob("*.pdf"))


def is_scanned_page(page) -> bool:
    """Flag a page with little text but at least one embedded image (KB-02)."""
    return (
        len(page.get_text("text", sort=True).strip()) < MIN_SCANNED_CHARS
        and len(page.get_images(full=False)) > 0
    )


def load_pdf(path: Path) -> dict:
    """Open `path` read-only and return document metadata plus per-page records."""
    path = Path(path)
    document_metadata = build_metadata(path, page=1)
    pages = []
    current_section = ""
    with pymupdf.open(path) as doc:
        for page_number, page in enumerate(doc, start=1):
            raw = page.get_text("text", sort=True)
            page_section = detect_section(raw)
            if page_section:
                current_section = page_section
            pages.append(
                {
                    "page": page_number,
                    "text": clean_text(raw),
                    "section": current_section,
                    "scanned": is_scanned_page(page),
                }
            )
    document = {key: document_metadata[key] for key in _DOCUMENT_KEYS}
    document["pages"] = pages
    document["scanned_pages"] = [page["page"] for page in pages if page["scanned"]]
    return document
