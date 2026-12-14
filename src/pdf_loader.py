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


def page_tables_markdown(page) -> str:
    """Return each detected table as Markdown joined by blank lines, else `""`."""
    try:
        tables = page.find_tables().tables
        return "\n\n".join(table.to_markdown() for table in tables)
    except Exception:  # noqa: BLE001 - table detection must never break extraction
        return ""


def suppress_running_lines(pages: list[dict]) -> list[dict]:
    """Drop lines repeated on more than half of the pages (at least two)."""
    counts: dict[str, int] = {}
    for page in pages:
        for line in page["text"].splitlines():
            stripped = line.strip()
            if stripped:
                counts[stripped] = counts.get(stripped, 0) + 1

    repeated = {
        line for line, count in counts.items() if count >= 2 and count > len(pages) / 2
    }
    return [
        {
            **page,
            "text": "\n".join(
                line for line in page["text"].splitlines() if line.strip() not in repeated
            ),
        }
        for page in pages
    ]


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
            text = clean_text(raw)
            markdown = page_tables_markdown(page)
            if markdown:
                text = f"{text}\n\n{markdown}"
            pages.append(
                {
                    "page": page_number,
                    "text": text,
                    "section": current_section,
                    "scanned": is_scanned_page(page),
                }
            )
    pages = suppress_running_lines(pages)
    document = {key: document_metadata[key] for key in _DOCUMENT_KEYS}
    document["pages"] = pages
    document["scanned_pages"] = [page["page"] for page in pages if page["scanned"]]
    return document
