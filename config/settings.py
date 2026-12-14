"""Centralized environment-backed configuration for UIN Student Assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PLACEHOLDER_API_KEY = "your-google-api-key-here"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _resolve_path(raw_path: str, root: Path) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else root / path


@dataclass(frozen=True)
class Settings:
    """Immutable application configuration loaded from environment variables."""

    google_api_key: str
    gemini_chat_model: str
    gemini_embedding_model: str
    embedding_dimensions: int
    chunk_size: int
    chunk_overlap: int
    retrieval_top_k: int
    retrieval_score_threshold: float
    vectorstore_dir: Path
    data_raw_dir: Path
    data_processed_dir: Path
    chroma_db_dir: Path
    project_root: Path

    def validate(self, require_api_key: bool = True) -> None:
        """Validate numeric configuration bounds and optional API key presence."""
        if self.embedding_dimensions <= 0:
            raise ValueError("EMBEDDING_DIMENSIONS must be greater than 0.")
        if self.chunk_size <= 0:
            raise ValueError("CHUNK_SIZE must be greater than 0.")
        if not (0 <= self.chunk_overlap < self.chunk_size):
            raise ValueError("CHUNK_OVERLAP must satisfy 0 <= CHUNK_OVERLAP < CHUNK_SIZE.")
        if self.retrieval_top_k <= 0:
            raise ValueError("RETRIEVAL_TOP_K must be greater than 0.")
        if not (0.0 <= self.retrieval_score_threshold <= 1.0):
            raise ValueError("RETRIEVAL_SCORE_THRESHOLD must be between 0.0 and 1.0.")

        if require_api_key:
            key = self.google_api_key.strip()
            if not key or key == PLACEHOLDER_API_KEY:
                raise ValueError(
                    "GOOGLE_API_KEY is missing or still set to the placeholder value. "
                    "Copy .env.example to .env and set your real GOOGLE_API_KEY."
                )


def get_settings(
    env_file: Path | str | None = None,
    require_api_key: bool = False,
) -> Settings:
    """Load settings from environment variables (and optional .env file) and validate."""
    dotenv_path = Path(env_file) if env_file is not None else PROJECT_ROOT / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path, override=False)

    settings = Settings(
        google_api_key=os.getenv("GOOGLE_API_KEY", "").strip(),
        gemini_chat_model=os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite").strip(),
        gemini_embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001").strip(),
        embedding_dimensions=int(os.getenv("EMBEDDING_DIMENSIONS", "768")),
        chunk_size=int(os.getenv("CHUNK_SIZE", "1000")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
        retrieval_top_k=int(os.getenv("RETRIEVAL_TOP_K", "4")),
        retrieval_score_threshold=float(os.getenv("RETRIEVAL_SCORE_THRESHOLD", "0.35")),
        vectorstore_dir=_resolve_path(os.getenv("VECTORSTORE_DIR", "vectorstore"), PROJECT_ROOT),
        data_raw_dir=_resolve_path(os.getenv("DATA_RAW_DIR", "data/raw"), PROJECT_ROOT),
        data_processed_dir=_resolve_path(
            os.getenv("DATA_PROCESSED_DIR", "data/processed"), PROJECT_ROOT
        ),
        chroma_db_dir=_resolve_path(os.getenv("CHROMA_DB_DIR", "data/chroma_db"), PROJECT_ROOT),
        project_root=PROJECT_ROOT,
    )
    settings.validate(require_api_key=require_api_key)
    return settings
