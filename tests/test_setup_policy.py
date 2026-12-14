"""Behavioral policy tests for Phase 1 setup artifacts."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sensitive_and_generated_phase_one_paths_are_ignored() -> None:
    """Git must ignore secrets and generated stores while retaining .gitkeep files."""
    paths = (
        ".env",
        ".env.local",
        "vectorstore/chroma.sqlite3",
        "data/processed/extracted_documents/document.txt",
    )
    for path in paths:
        result = subprocess.run(
            [
                "git",
                "-c",
                f"safe.directory={PROJECT_ROOT.as_posix()}",
                "check-ignore",
                "--quiet",
                path,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr

    tracked_placeholders = (
        "vectorstore/.gitkeep",
        "data/processed/extracted_documents/.gitkeep",
    )
    for placeholder in tracked_placeholders:
        placeholder_result = subprocess.run(
            [
                "git",
                "-c",
                f"safe.directory={PROJECT_ROOT.as_posix()}",
                "check-ignore",
                "--quiet",
                placeholder,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert placeholder_result.returncode == 1, placeholder_result.stderr


def test_phase_two_source_and_generated_paths_are_ignored() -> None:
    """Git must ignore source PDFs and Phase 2 artifacts while retaining .gitkeep files."""
    ignored_paths = (
        "data/raw/akademik/D999 - contoh.pdf",
        "data/processed/chunks/chunks.jsonl",
        "data/processed/ingestion_report.json",
        "data/chroma_db/chroma.sqlite3",
    )
    for path in ignored_paths:
        result = subprocess.run(
            [
                "git",
                "-c",
                f"safe.directory={PROJECT_ROOT.as_posix()}",
                "check-ignore",
                "--quiet",
                path,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{path}: {result.stderr}"

    tracked_placeholders = (
        "data/raw/akademik/.gitkeep",
        "data/processed/chunks/.gitkeep",
        "data/chroma_db/.gitkeep",
    )
    for placeholder in tracked_placeholders:
        placeholder_result = subprocess.run(
            [
                "git",
                "-c",
                f"safe.directory={PROJECT_ROOT.as_posix()}",
                "check-ignore",
                "--quiet",
                placeholder,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert placeholder_result.returncode == 1, f"{placeholder}: {placeholder_result.stderr}"


def test_python_source_contains_no_google_api_key_literal() -> None:
    """Source must obtain Google credentials at runtime rather than embed a key."""
    google_api_key_pattern = re.compile(r"AIza[0-9A-Za-z_-]{35}")
    source_files = [
        path
        for path in PROJECT_ROOT.rglob("*.py")
        if ".venv" not in path.parts and ".git" not in path.parts
    ]

    matches = [
        str(path.relative_to(PROJECT_ROOT))
        for path in source_files
        if google_api_key_pattern.search(path.read_text(encoding="utf-8"))
    ]

    assert not matches, f"Hardcoded Google API key found in: {', '.join(matches)}"


def test_requirements_use_active_packages_and_exclude_deprecated_ones() -> None:
    """The install manifest must preserve the Phase 1 dependency policy."""
    requirement_lines = {
        line.split("=", 1)[0].split(">", 1)[0].split("<", 1)[0].strip().lower()
        for line in (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    required = {
        "langchain-google-genai",
        "langchain-core",
        "langchain-chroma",
        "chromadb",
        "langchain-text-splitters",
        "pymupdf",
        "streamlit",
        "python-dotenv",
        "pytest",
    }
    deprecated = {"google-generativeai", "langchain-community"}

    assert required <= requirement_lines
    assert not (deprecated & requirement_lines)
