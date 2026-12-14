"""Unit tests for src/chunking chunk records and overlap behavior."""

from __future__ import annotations

import random

from src.chunking import CHUNK_SEPARATORS, chunk_document, chunk_page

BASE_METADATA = {
    "document_id": "D001",
    "source": "D001 - Pedoman 2024.pdf",
    "category": "akademik",
    "year": "2024",
    "page": 1,
    "section": "BAB I",
}
EXPECTED_KEYS = set(BASE_METADATA) | {"chunk_index", "text"}


def _unbroken_word(length: int) -> str:
    rng = random.Random(1234)
    return "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))


def test_structural_separators_split_before_generic_fallback() -> None:
    text = (
        "Pasal 1 Ketentuan umum berlaku untuk seluruh mahasiswa aktif.\n"
        "Pasal 2 Ketentuan khusus berlaku untuk penerima beasiswa."
    )
    assert CHUNK_SEPARATORS[:2] == ["\nBAB ", "\nPasal "]

    chunks = chunk_page(text, BASE_METADATA, chunk_size=90, chunk_overlap=0)

    assert len(chunks) > 1
    assert all(chunk["text"].strip().startswith(("Pasal 1", "Pasal 2")) for chunk in chunks)


def test_long_unbroken_word_respects_size_and_overlap() -> None:
    text = _unbroken_word(2_500)

    chunks = chunk_page(text, BASE_METADATA, chunk_size=1000, chunk_overlap=150)
    pieces = [chunk["text"] for chunk in chunks]

    assert all(len(piece) <= 1000 for piece in pieces)
    starts = [text.find(piece) for piece in pieces]
    assert all(start >= 0 for start in starts)
    assert starts[1] == starts[0] + (1000 - 150)


def test_blank_text_yields_no_chunks() -> None:
    assert chunk_page("", BASE_METADATA, 1000, 150) == []
    assert chunk_page("   \n\t ", BASE_METADATA, 1000, 150) == []


def test_metadata_passthrough_and_monotonic_chunk_index() -> None:
    text = " ".join(f"kata{i}" for i in range(600))
    base = dict(BASE_METADATA)

    chunks = chunk_page(text, base, chunk_size=100, chunk_overlap=20, start_index=7)

    assert len(chunks) > 1
    assert all(set(chunk) == EXPECTED_KEYS for chunk in chunks)
    assert all(chunk["chunk_index"] == 7 + i for i, chunk in enumerate(chunks))
    assert base == BASE_METADATA


def test_chunk_document_keeps_pages_distinct_and_index_running() -> None:
    document = {
        "document_id": "D001",
        "source": "D001 - Pedoman 2024.pdf",
        "category": "akademik",
        "year": "2024",
        "pages": [
            {"page": 1, "text": "Halaman pertama.", "section": "BAB I"},
            {"page": 2, "text": "Halaman kedua.", "section": "BAB I"},
        ],
    }

    chunks = chunk_document(document, chunk_size=1000, chunk_overlap=150)

    assert [chunk["page"] for chunk in chunks] == [1, 2]
    assert [chunk["chunk_index"] for chunk in chunks] == [0, 1]


def test_short_text_yields_exactly_one_chunk() -> None:
    chunks = chunk_page("Kalimat pendek.", BASE_METADATA, 1000, 150)

    assert len(chunks) == 1
    assert chunks[0]["text"] == "Kalimat pendek."
