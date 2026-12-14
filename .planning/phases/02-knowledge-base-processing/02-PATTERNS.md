# Phase 2: Knowledge Base Processing - Pattern Map

**Mapped:** 2026-12-14
**Files analyzed:** 13 (7 new modules/tests, 4 new/modified config-docs, 2 modified docs)
**Analogs found:** 11 / 13

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `src/pdf_loader.py` | service | file-I/O (batch) | `scripts/verify_setup.py` (repo-root import + main guard) | partial |
| `src/preprocessing.py` | utility | transform | — (no text-transform module exists) | none |
| `src/chunking.py` | service | transform (batch) | — (`langchain-text-splitters` unpinned usage in code) | none |
| `src/metadata.py` | utility | transform | `config/settings.py` (pure-Python dataclass/helper style) | partial |
| `scripts/ingest_documents.py` | controller (CLI) | file-I/O, batch | `scripts/verify_setup.py` | exact |
| `config/settings.py` (modify) | config | request-response (env load) | itself | exact |
| `tests/test_pdf_loader.py` | test | file-I/O, batch | `tests/test_settings.py` | role-match |
| `tests/test_preprocessing.py` | test | transform | `tests/test_settings.py` | role-match |
| `tests/test_chunking.py` | test | transform | `tests/test_settings.py` | role-match |
| `tests/test_metadata.py` | test | transform | `tests/test_settings.py` | role-match |
| `tests/test_ingest_documents.py` | test | file-I/O, batch | `tests/test_verify_setup.py` | exact |
| `.gitignore` (modify) | config | — | itself | exact |
| `.env.example` (modify) | config | — | itself | exact |
| `README.md` (modify) | docs | — | itself | exact |

---

## Pattern Assignments

### `scripts/ingest_documents.py` (controller/CLI, file-I/O batch)

**Analog:** `scripts/verify_setup.py` (whole file, 100 lines — copy the skeleton exactly)

**Repo-root bootstrap + import order** (lines 1-14):
```python
"""Offline ingestion CLI: raw PDFs -> cleaned, chunked records under data/processed/."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import get_settings  # noqa: E402
```
Every `scripts/*.py` must use this `PROJECT_ROOT` + `sys.path.insert` block so it runs from any cwd.

**Argument + exit-code pattern** (lines 61-96):
```python
def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw PDFs into chunk records.")
    parser.add_argument("--dry-run", action="store_true", help="List PDFs without writing output.")
    args = parser.parse_args()

    try:
        settings = get_settings(require_api_key=False)
        ...
    except Exception as exc:
        print(f"Ingestion failed: {exc}", file=sys.stderr)
        return 1

    print(f"Ingestion complete: {n_documents} documents, {n_chunks} chunks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

**Per-item failure isolation** (adapt from lines 70-92): wrap each PDF in `try/except Exception` inside the loop, log the failing path, and continue — never let one bad PDF abort the batch (ROADMAP criterion 1). Return `1` only if *all* inputs failed.

**TO DETERMINE IN PLAN:** script name. Nothing in CONTEXT/ROADMAP names it; Phase 3 owns `build/update/inspect_knowledge_base.py`, so pick a non-conflicting name (e.g. `ingest_documents.py`) and keep it UI-decoupled per CONTEXT code_context.

---

### `src/pdf_loader.py` (service, file-I/O batch)

**Analog:** `scripts/verify_setup.py` for the import style; no existing PyMuPDF code exists.

**Imports convention** — package modules import `config.*` absolutely (as `app.py` line 5 and tests do):
```python
from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pymupdf

from config.settings import Settings
```

**Contract to honor (from ROADMAP Phase 2.1-2.2):**
- `Path(settings.data_raw_dir).rglob("*.pdf")` — never open a file for writing under `data_raw_dir` (D-01).
- Page text page-by-page, 1-indexed: `for page_no, page in enumerate(doc, start=1)`.
- Scanned detection: `len(page.get_text().strip()) < 30 and page.get_images()` → record flagged, not dropped.
- Always `doc.close()`; prefer `with pymupdf.open(path) as doc:`.
- Return a plain `list[dict]` / generator of records (`document_id`, `source`, `category`, `pages[]`) — no eager Chroma/embedding imports. Keep module import side-effect free so tests can import without an API key.

---

### `src/preprocessing.py` & `src/chunking.py` (utility/service, transform)

**No analog exists.** Use RESEARCH/stack patterns; still match house style: module docstring, `from __future__ import annotations`, type hints, pure functions (input → output, no global state) so they are trivially unit-testable like `config/settings.py`.

**Chunking contract (ROADMAP 2.3):** `RecursiveCharacterTextSplitter` (from `langchain-text-splitters`, already pinned) with `chunk_size=settings.chunk_size` (1000), `chunk_overlap=settings.chunk_overlap` (150). Split **per page** so each chunk inherits correct `page` metadata.

**Preprocessing must:** de-hyphenate `word-\nword` line wraps, collapse whitespace, strip repeated headers/footers — no PDF or OCR deps.

---

### `src/metadata.py` (utility, transform)

**Analog:** `config/settings.py` (`_resolve_path`-style small pure helpers, lines 15-17).

**Filename convention discovered in `data/raw/`** (all 32 PDFs follow it):
```
D001 - SOP Pelaksanaan Kerja Praktek dan Studi Literatur.pdf
D034 - SK Standar Pelayanan Tahun 2026.pdf
```
So `document_id` = `D001`-style prefix (`path.stem.split(" - ")[0]`), `source` = filename, `category` = immediate parent directory name (`path.parent.name`), `year` = regex `\b(19|20)\d{2}\b` over filename/title else `"unknown"`. `section` defaults to `""`/`"body"` unless a heading is detected.

**House style excerpt** (settings.py lines 15-17) to mirror — tiny pure function, no class needed:
```python
def _resolve_path(raw_path: str, root: Path) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else root / path
```

---

### `config/settings.py` (config, modify)

**Analog:** itself.

**Changes (D-04):** add exactly one new field + env var, following lines 67-79 pattern:
```python
        data_processed_dir=_resolve_path(
            os.getenv("DATA_PROCESSED_DIR", "data/processed"), PROJECT_ROOT
        ),
        chroma_db_dir=_resolve_path(os.getenv("CHROMA_DB_DIR", "data/chroma_db"), PROJECT_ROOT),
```
- Add matching fields to the frozen dataclass (lines 20-34) and, if numeric, a bound in `validate` (lines 36-55).
- Keep `get_settings(require_api_key=False)` the default — ingestion must run offline.
- Update `tests/test_settings.py::ENV_VARS` (lines 11-22) and the defaults test (lines 31-41) in the same change, or the existing suite still passes only by accident.

---

### Tests (all, pytest)

**Unit analog:** `tests/test_settings.py`.

**Structure to copy** (lines 1-9, 25-41):
```python
"""Unit tests for src/pdf_loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.pdf_loader import ...  # absolute imports, repo root is on sys.path via tests/__init__.py


def test_...(tmp_path: Path) -> None:
    ...
```

**Watch out:** `tests/` has `__init__.py`, so pytest prepends the repo root — `from src.x import y` and `from config.settings import ...` both work with no `conftest.py`/`pyproject.toml` (none exist).

**E2E CLI analog:** `tests/test_verify_setup.py` (lines 10-24) — run the script as a subprocess, assert exit code + stdout marker:
```python
PROJECT_ROOT = Path(__file__).resolve().parents[1]

def test_ingest_runs_end_to_end(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "scripts/ingest_documents.py", "--dry-run"],
        cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
```
For PDF fixtures, generate a tiny PDF in `tmp_path` via `pymupdf.open() / page.insert_text() / doc.save()` rather than committing binaries (D-05).

**Required metadata assertions (ROADMAP 2.4):** `document_id`, `source`, `category`, `year` (or `"unknown"`), `page`, `section` present and correct on every chunk.

---

### `.gitignore` (modify, D-05)

**Analog:** existing block, exact convention:
```gitignore
# Generated data & vectorstore
vectorstore/*
!vectorstore/.gitkeep
data/processed/extracted_documents/*
!data/processed/extracted_documents/.gitkeep
```
Add the same `dir/*` + `!dir/.gitkeep` pair for any new processed sub-dir (e.g. `data/processed/chunks/`) and `data/chroma_db/*`. Do **not** add `data/raw/*` (PDFs must stay tracked sources; the Phase 1 policy test `tests/test_setup_policy.py` lines 13-57 asserts ignore behavior with `git check-ignore`).

---

### `.env.example` + `README.md` (modify)

- `.env.example`: append under `# Storage paths`: `DATA_PROCESSED_DIR=data/processed` and `CHROMA_DB_DIR=data/chroma_db` (mirror lines 18-20 style).
- `README.md`: add a "## Knowledge Base Ingestion" section between "Setup" and "Verification" with the D-06 instruction: place the 32 official PDFs in `data/raw/{akademik,kemahasiswaan,beasiswa,administrasi}/`, then run `.venv\Scripts\python.exe scripts\ingest_documents.py`. Match existing PowerShell command-block style.

---

## Shared Patterns

### Offline-safe imports
**Source:** `config/settings.py` line 60 (`require_api_key: bool = False`), `scripts/verify_setup.py` line 74 (`--offline`).
**Apply to:** every Phase 2 module/script/test. Nothing in Phase 2 may import embeddings or require `GOOGLE_API_KEY`; tests must pass with no `.env`.

### Path resolution
**Source:** `config/settings.py` lines 12, 15-17.
**Apply to:** ingestion script + loader. Always resolve against `settings.project_root`/`PROJECT_ROOT`; never `os.getcwd()`.

### Error handling & logging
**Source:** `scripts/verify_setup.py` lines 90-92.
**Apply to:** ingestion CLI. Catch `Exception`, print to `sys.stderr`, return non-zero; log per-PDF failures and continue.

### Generated-artifact hygiene
**Source:** `.gitignore` + `tests/test_setup_policy.py`.
**Apply to:** any new output directory. Create-if-absent (D-02) + `.gitkeep` exception; never write into `data/raw/`.

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `src/preprocessing.py` | utility | transform | No text-normalization code exists yet |
| `src/chunking.py` | service | transform | `langchain-text-splitters` installed but unused; use RESEARCH.md + ROADMAP 2.3 params |

## Metadata

**Analog search scope:** `src/`, `scripts/`, `config/`, `tests/`, `data/` (file listing only), repo root config files
**Files scanned:** all 20 non-venv source/config/doc files
**Tracked-source note:** Phase 1 source files (`config/`, `src/`, `tests/`, `scripts/`) exist on disk but are **untracked** in git (`git ls-files` shows only `.planning/` + `README.md`); they are not gitignored mirrors, so they are valid analogs.
**Pattern extraction date:** 2026-12-14
