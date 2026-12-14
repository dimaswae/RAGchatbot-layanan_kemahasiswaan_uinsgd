"""Unit tests for src/pdf_loader page extraction and scan detection."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pymupdf
import pytest

from src.pdf_loader import (
    discover_pdfs,
    is_scanned_page,
    load_pdf,
    page_tables_markdown,
    suppress_running_lines,
)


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


def test_repeated_running_header_is_suppressed(tmp_path: Path) -> None:
    header = "Pedoman Akademik UIN SGD"
    pdf = _make_pdf(
        tmp_path / "header.pdf",
        [
            f"{header}\nIsi halaman satu.",
            f"{header}\nIsi halaman dua.",
            f"{header}\nIsi halaman tiga.",
        ],
    )

    document = load_pdf(pdf)

    for page, body in zip(document["pages"], ["satu", "dua", "tiga"]):
        assert header not in page["text"]
        assert f"Isi halaman {body}." in page["text"]


def test_line_on_one_page_only_is_preserved(tmp_path: Path) -> None:
    pdf = _make_pdf(
        tmp_path / "unique.pdf",
        [
            "Catatan khusus hanya sekali\nIsi satu.",
            "Isi dua.",
            "Isi tiga.",
        ],
    )

    document = load_pdf(pdf)

    assert "Catatan khusus hanya sekali" in document["pages"][0]["text"]


def test_page_tables_markdown_joins_tables() -> None:
    table = MagicMock()
    table.to_markdown.return_value = "| a | b |"
    finder = MagicMock()
    finder.tables = [table]
    page = MagicMock()
    page.find_tables.return_value = finder

    assert page_tables_markdown(page) == "| a | b |"


def test_page_tables_markdown_returns_empty_on_detection_failure() -> None:
    page = MagicMock()
    page.find_tables.side_effect = RuntimeError("table detection unavailable")

    assert page_tables_markdown(page) == ""


def test_load_pdf_survives_tableless_page(tmp_path: Path) -> None:
    pdf = _make_pdf(tmp_path / "plain.pdf", ["Isi biasa tanpa tabel."])

    document = load_pdf(pdf)

    assert "Isi biasa tanpa tabel." in document["pages"][0]["text"]


def test_table_markdown_is_appended_inside_the_page_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("src.pdf_loader.page_tables_markdown", lambda page: "| a | b |")
    pdf = _make_pdf(tmp_path / "table.pdf", ["Isi dengan tabel."])

    document = load_pdf(pdf)

    assert len(document["pages"]) == 1
    assert document["pages"][0]["text"] == "Isi dengan tabel.\n\n| a | b |"


def test_suppress_running_lines_does_not_mutate_input() -> None:
    pages = [
        {"page": 1, "text": "Header\nIsi satu."},
        {"page": 2, "text": "Header\nIsi dua."},
    ]

    result = suppress_running_lines(pages)

    assert result[0]["text"] == "Isi satu."
    assert result[1]["text"] == "Isi dua."
    assert pages[0]["text"] == "Header\nIsi satu."

