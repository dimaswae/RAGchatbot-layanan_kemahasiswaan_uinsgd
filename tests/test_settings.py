"""Unit tests for config.settings."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.settings import PLACEHOLDER_API_KEY, Settings, get_settings

ENV_VARS = (
    "GOOGLE_API_KEY",
    "GEMINI_CHAT_MODEL",
    "GEMINI_EMBEDDING_MODEL",
    "EMBEDDING_DIMENSIONS",
    "CHUNK_SIZE",
    "CHUNK_OVERLAP",
    "RETRIEVAL_TOP_K",
    "RETRIEVAL_SCORE_THRESHOLD",
    "VECTORSTORE_DIR",
    "DATA_RAW_DIR",
    "DATA_PROCESSED_DIR",
    "CHROMA_DB_DIR",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ENV_VARS:
        monkeypatch.delenv(var, raising=False)


def test_get_settings_defaults(tmp_path: Path) -> None:
    settings = get_settings(env_file=tmp_path / "missing.env")

    assert isinstance(settings, Settings)
    assert settings.gemini_chat_model == "gemini-3.5-flash-lite"
    assert settings.gemini_embedding_model == "gemini-embedding-001"
    assert settings.embedding_dimensions == 768
    assert settings.chunk_size == 1000
    assert settings.chunk_overlap == 150
    assert settings.retrieval_top_k == 4
    assert settings.retrieval_score_threshold == 0.35
    assert settings.data_processed_dir == PROJECT_ROOT / "data/processed"
    assert settings.chroma_db_dir == PROJECT_ROOT / "data/chroma_db"


def test_get_settings_storage_dirs_override(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DATA_PROCESSED_DIR", "custom/processed")
    monkeypatch.setenv("CHROMA_DB_DIR", str(tmp_path / "chroma"))

    settings = get_settings(env_file=tmp_path / "missing.env")

    assert settings.data_processed_dir == PROJECT_ROOT / "custom/processed"
    assert settings.chroma_db_dir == tmp_path / "chroma"
    assert settings.data_processed_dir.is_absolute()
    assert settings.chroma_db_dir.is_absolute()


def test_get_settings_env_overrides(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key-123")
    monkeypatch.setenv("CHUNK_SIZE", "800")
    monkeypatch.setenv("CHUNK_OVERLAP", "100")
    monkeypatch.setenv("RETRIEVAL_TOP_K", "6")
    monkeypatch.setenv("RETRIEVAL_SCORE_THRESHOLD", "0.5")

    settings = get_settings(env_file=tmp_path / "missing.env", require_api_key=True)

    assert settings.google_api_key == "test-key-123"
    assert settings.chunk_size == 800
    assert settings.chunk_overlap == 100
    assert settings.retrieval_top_k == 6
    assert settings.retrieval_score_threshold == 0.5


@pytest.mark.parametrize("bad_key", ["", "   ", PLACEHOLDER_API_KEY])
def test_get_settings_requires_valid_api_key(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, bad_key: str
) -> None:
    if bad_key:
        monkeypatch.setenv("GOOGLE_API_KEY", bad_key)

    with pytest.raises(ValueError, match="GOOGLE_API_KEY"):
        get_settings(env_file=tmp_path / "missing.env", require_api_key=True)


def test_get_settings_rejects_invalid_numeric_config(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("CHUNK_SIZE", "500")
    monkeypatch.setenv("CHUNK_OVERLAP", "500")

    with pytest.raises(ValueError, match="CHUNK_OVERLAP"):
        get_settings(env_file=tmp_path / "missing.env")
