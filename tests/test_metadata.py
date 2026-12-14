"""Unit tests for src/metadata helpers."""

from __future__ import annotations

from pathlib import Path

from src.metadata import (
    build_metadata,
    detect_section,
    extract_document_id,
    extract_year,
)


def test_extract_document_id_prefix_and_fallback() -> None:
    assert extract_document_id("D001 - SOP Pelaksanaan Kerja Praktek") == "D001"
    assert extract_document_id("Pedoman Akademik") == "Pedoman Akademik"


def test_extract_year_real_and_unknown() -> None:
    assert extract_year("SK Standar Pelayanan Tahun 2026") == "2026"
    assert extract_year("Pedoman Akademik") == "unknown"
    assert extract_year("") == "unknown"


def test_build_metadata_has_exactly_six_keys() -> None:
    metadata = build_metadata(Path("data/raw/akademik/D001 - Pedoman 2024.pdf"), page=3, section="BAB I")

    assert set(metadata) == {
        "document_id",
        "source",
        "category",
        "year",
        "page",
        "section",
    }
    assert metadata["document_id"] == "D001"
    assert metadata["source"] == "D001 - Pedoman 2024.pdf"
    assert metadata["category"] == "akademik"
    assert metadata["year"] == "2024"
    assert metadata["page"] == 3
    assert isinstance(metadata["page"], int)
    assert metadata["section"] == "BAB I"


def test_detect_section_heading_and_plain_text() -> None:
    assert "BAB II" in detect_section("BAB II\nKetentuan Umum")
    assert detect_section("Ketentuan Umum biasa") == ""
