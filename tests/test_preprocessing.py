"""Unit tests for src/preprocessing.clean_text."""

from __future__ import annotations

from src.preprocessing import clean_text


def test_line_wrap_hyphenation_is_repaired() -> None:
    assert clean_text("pem-\nbangunan") == "pembangunan"


def test_inline_reduplication_is_preserved() -> None:
    assert clean_text("undang-undang") == "undang-undang"


def test_soft_hyphen_is_removed() -> None:
    assert clean_text("baris\u00adbaru") == "barisbaru"


def test_page_number_line_removed_and_paragraphs_kept() -> None:
    assert clean_text("Kalimat pertama.\n\n\n12\n\nKalimat kedua.") == (
        "Kalimat pertama.\n\nKalimat kedua."
    )


def test_utf8_characters_and_dashes_survive() -> None:
    assert clean_text("  Kéberhasilan – Layanan  ") == "Kéberhasilan – Layanan"


def test_one_megabyte_plain_text_is_processed() -> None:
    source = "kata " * 200_000

    result = clean_text(source)

    assert isinstance(result, str)
    assert len(result) == len(source) - 1
