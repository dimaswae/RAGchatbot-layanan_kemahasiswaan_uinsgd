"""Unit tests for src/pdf_loader page extraction and scan detection."""

from __future__ import annotations

from pathlib import Path

import pymupdf

from src.pdf_loader import discover_pdfs, is_scanned_page, load_pdf


def _make_pdf(path: Path, page_texts: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return path


def _make_image_page_pdf(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 8, 8), 0)
    page.insert_image(pymupdf.Rect(100, 100, 200, 200), stream=pix.tobytes("png"))
    doc.save(path)
    doc.close()
    return path


def test_discover_pdfs_sorted_and_ignores_non_pdfs(tmp_path: Path) -> None:
    _make_pdf(tmp_path / "b.pdf", ["b"])
    _make_pdf(tmp_path / "nested" / "a.pdf", ["a"])
    (tmp_path / "notes.txt").write_text("ignore me", encoding="utf-8")

    found = discover_pdfs(tmp_path)

    assert found == sorted(found)
    assert {p.name for p in found} == {"a.pdf", "b.pdf"}


def test_load_pdf_numbers_pages_contiguously(tmp_path: Path) -> None:
    pdf = _make_pdf(tmp_path / "doc.pdf", ["satu", "dua", "tiga"])

    document = load_pdf(pdf)

    assert [page["page"] for page in document["pages"]] == [1, 2, 3]


def test_single_page_pdf_has_only_page_one(tmp_path: Path) -> None:
    pdf = _make_pdf(tmp_path / "single.pdf", ["only page"])

    document = load_pdf(pdf)

    assert [page["page"] for page in document["pages"]] == [1]


def test_is_scanned_page_threshold(tmp_path: Path) -> None:
    short_pdf = _make_image_page_pdf(tmp_path / "short.pdf", "A" * 29)
    exact_pdf = _make_image_page_pdf(tmp_path / "exact.pdf", "A" * 30)

    short_doc = pymupdf.open(short_pdf)
    exact_doc = pymupdf.open(exact_pdf)
    try:
        assert is_scanned_page(short_doc[0]) is True
        assert is_scanned_page(exact_doc[0]) is False
    finally:
        short_doc.close()
        exact_doc.close()


def test_image_only_page_is_flagged(tmp_path: Path) -> None:
    pdf = _make_image_page_pdf(tmp_path / "scan.pdf")

    document = load_pdf(pdf)

    assert document["pages"][0]["scanned"] is True
    assert document["scanned_pages"] == [1]
