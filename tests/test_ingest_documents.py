"""End-to-end CLI tests for scripts/ingest_documents.py (fixture PDFs only)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[1]
METADATA_KEYS = {"document_id", "source", "category", "year", "page", "section"}


def _make_pdf(path: Path, page_texts: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return path


def _run_cli(source: Path, output: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "scripts/ingest_documents.py",
            "--source-dir",
            str(source),
            "--output-dir",
            str(output),
            *extra,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _read_chunks(output: Path) -> list[dict]:
    chunks_file = output / "chunks" / "chunks.jsonl"
    return [
        json.loads(line)
        for line in chunks_file.read_text(encoding="utf-8").splitlines()
        if line
    ]


def test_ingest_single_document_end_to_end(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "akademik"
    pdf = _make_pdf(
        raw / "D999 - Panduan Kéberhasilan 2026.pdf", ["Halaman satu", "Halaman dua"]
    )
    before = {p.name: p.read_bytes() for p in raw.iterdir()}
    output = tmp_path / "out"

    result = _run_cli(raw, output)

    assert result.returncode == 0, result.stderr
    chunks_file = output / "chunks" / "chunks.jsonl"
    assert chunks_file.exists()

    records = _read_chunks(output)
    assert records
    for record in records:
        assert METADATA_KEYS <= set(record)
        assert record["document_id"] == "D999"
        assert record["category"] == "akademik"
        assert record["year"] == "2026"
        assert record["source"] == pdf.name
    assert {record["page"] for record in records} == {1, 2}

    assert b"\xc3\xa9" in chunks_file.read_bytes()

    report = json.loads((output / "ingestion_report.json").read_text(encoding="utf-8"))
    assert report["documents_processed"] == 1
    assert report["chunk_count"] == len(records)

    assert {p.name: p.read_bytes() for p in raw.iterdir()} == before


def test_corrupt_files_are_isolated(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "akademik"
    valid = _make_pdf(raw / "D001 - Valid 2025.pdf", ["isi valid"])
    (raw / "rusak.pdf").write_bytes(b"")
    (raw / "bukan-pdf.pdf").write_bytes(b"not a pdf")
    before = {p.name: p.read_bytes() for p in raw.iterdir()}
    output = tmp_path / "out"

    result = _run_cli(raw, output)

    assert result.returncode == 0, result.stderr
    report = json.loads((output / "ingestion_report.json").read_text(encoding="utf-8"))
    failed_sources = {failure["source"] for failure in report["failures"]}
    assert {"rusak.pdf", "bukan-pdf.pdf"} <= failed_sources
    assert report["documents_processed"] == 1
    records = _read_chunks(output)
    assert records and all(record["source"] == valid.name for record in records)
    assert {p.name: p.read_bytes() for p in raw.iterdir()} == before


def test_empty_source_directory_returns_nonzero(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()

    result = _run_cli(raw, tmp_path / "out")

    assert result.returncode == 1
    assert "no PDFs found" in (result.stderr + result.stdout)
    assert (result.stderr + result.stdout).isascii()


def test_dry_run_writes_nothing(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    _make_pdf(raw / "D001 - Valid 2025.pdf", ["isi valid"])
    output = tmp_path / "out"

    result = _run_cli(raw, output, "--dry-run")

    assert result.returncode == 0, result.stderr
    assert not output.exists()


def test_dateless_filename_yields_unknown_year(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "akademik"
    _make_pdf(raw / "D500 - Pedoman Akademik.pdf", ["isi"])
    output = tmp_path / "out"

    result = _run_cli(raw, output)

    assert result.returncode == 0, result.stderr
    records = _read_chunks(output)
    assert records
    assert {record["year"] for record in records} == {"unknown"}


def test_section_rolls_forward_across_pages(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "akademik"
    _make_pdf(raw / "D010 - Buku 2024.pdf", ["BAB II", "isi tanpa judul"])
    output = tmp_path / "out"

    result = _run_cli(raw, output)

    assert result.returncode == 0, result.stderr
    records = _read_chunks(output)
    page_two = [record for record in records if record["page"] == 2]
    assert page_two
    assert all("BAB II" in record["section"] for record in page_two)
    assert all(value is not None for record in records for value in record.values())

