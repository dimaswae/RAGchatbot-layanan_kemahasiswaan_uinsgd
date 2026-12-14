---
phase: 02-knowledge-base-processing
plan: 01
subsystem: knowledge-base
tags: [pymupdf, langchain-text-splitters, chunking, metadata, ingestion-cli]

requires:
  - phase: 01-project-setup
    provides: frozen Settings pattern, data/raw PDF collection, pinned pymupdf and langchain-text-splitters

provides:
  - data_processed_dir and chroma_db_dir settings fields (D-02, D-03)
  - read-only PyMuPDF per-page loader with scanned-page detection
  - filename-derived metadata with year fallback and rolling section
  - pure text cleaning and per-page recursive chunking
  - offline ingest_documents CLI writing UTF-8 chunks.jsonl + ingestion_report.json

affects: [03-vector-indexing, 04-retrieval, 05-streamlit-ui]

actuals:
  tokens: 6512
  tasks: 3
  commits: 3
  plan_head_before: 71c1e25
  plan_head_after: b448aa8

tech-stack:
  added: []
  patterns:
    - "Offline-safe module imports: no embeddings/API key in Phase 2 source"
    - "Per-file try/except isolation in batch CLI"
    - "Fixed output filenames under data/processed/, never derived from PDF stems"

key-files:
  created:
    - src/pdf_loader.py
    - src/metadata.py
    - src/preprocessing.py
    - src/chunking.py
    - scripts/ingest_documents.py
    - tests/test_pdf_loader.py
    - tests/test_metadata.py
    - tests/test_ingest_documents.py
  modified:
    - config/settings.py
    - tests/test_settings.py

key-decisions:
  - "chunks.jsonl written with ensure_ascii=False so accented Bahasa Indonesia text survives"
  - "Output paths are fixed literals; untrusted PDF stems never influence write locations"
  - "Scanned pages are flagged in ingestion_report.json; OCR execution deferred out of Phase 2"
  - "Stale vectorstore/ references in ROADMAP Phase 3 and PROJECT.md left for Phase 3 planning"

patterns-established:
  - "Loader opens PDFs read-only via with pymupdf.open(path); sources never mutated"
  - "Page records carry page, text, section, scanned; chunks carry the six KB-04 metadata keys + chunk_index"
  - "Rolling section: non-empty BAB/Pasal detection updates current section, otherwise inherited"

requirements-completed: [KB-01, KB-02, KB-04]

coverage:
  - id: D1
    description: "Storage settings expose data_processed_dir and chroma_db_dir with env overrides"
    requirement: KB-01
    verification:
      - kind: unit
        ref: tests/test_settings.py#test_get_settings_defaults
        status: pass
      - kind: unit
        ref: tests/test_settings.py#test_get_settings_storage_dirs_override
        status: pass
    human_judgment: false
  - id: D2
    description: "Read-only PyMuPDF extraction yields 1-indexed contiguous pages and leaves sources byte-identical"
    requirement: KB-01
    verification:
      - kind: unit
        ref: tests/test_pdf_loader.py#test_load_pdf_numbers_pages_contiguously
        status: pass
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_ingest_single_document_end_to_end
        status: pass
    human_judgment: false
  - id: D3
    description: "Filename metadata: D### document_id, honest unknown year, rolling BAB/Pasal section"
    requirement: KB-04
    verification:
      - kind: unit
        ref: tests/test_metadata.py
        status: pass
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_dateless_filename_yields_unknown_year
        status: pass
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_section_rolls_forward_across_pages
        status: pass
    human_judgment: false
  - id: D4
    description: "Cleaning and per-page chunking emit UTF-8 records with all six metadata keys"
    requirement: KB-04
    verification:
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_ingest_single_document_end_to_end
        status: pass
    human_judgment: false
  - id: D5
    description: "Scanned/image-only pages are flagged in ingestion_report.json, never dropped"
    requirement: KB-02
    verification:
      - kind: unit
        ref: tests/test_pdf_loader.py#test_is_scanned_page_threshold
        status: pass
      - kind: unit
        ref: tests/test_pdf_loader.py#test_image_only_page_is_flagged
        status: pass
    human_judgment: false
  - id: D6
    description: "Corrupt/zero-byte PDFs isolated per file; exit codes correct; --dry-run writes nothing"
    requirement: KB-01
    verification:
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_corrupt_files_are_isolated
        status: pass
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_empty_source_directory_returns_nonzero
        status: pass
      - kind: e2e
        ref: tests/test_ingest_documents.py#test_dry_run_writes_nothing
        status: pass
    human_judgment: false

duration: ~15min
completed: 2026-12-14
status: complete
---

# Phase 2 Plan 1: End-to-End PDF Ingestion Summary

**Read-only PyMuPDF ingestion pipeline producing UTF-8, metadata-complete chunk records under `data/processed/` with scanned-page flagging and per-file failure isolation**

## Performance

- **Duration:** ~15 min
- **Started:** 2026-12-14T18:28:00+07:00
- **Completed:** 2026-12-14T18:45:00+07:00
- **Tasks:** 3
- **Files modified:** 10 (712 insertions)

## Accomplishments
- Added `data_processed_dir` and `chroma_db_dir` to the frozen `Settings` dataclass (D-02, D-03), fully env-overridable.
- Built `src/pdf_loader.py`, `src/metadata.py`, `src/preprocessing.py`, `src/chunking.py` as offline-safe, side-effect-free modules.
- `scripts/ingest_documents.py` runs the whole path: discover → read-only extract → clean → chunk → UTF-8 `chunks/chunks.jsonl` + `ingestion_report.json`.
- Scanned/image-only pages are flagged (29/30-char threshold + embedded image) and reported, never silently dropped.
- Zero-byte and non-PDF files are isolated per file; the batch still exits 0 when at least one document processes.

## Task Commits

1. **Task 1: End-to-end ingestion of one fixture PDF** - `3dff374` (feat)
2. **Task 2: Scanned-page detection and per-PDF failure isolation** - `e4d4dc5` (feat)
3. **Task 3: Metadata accuracy and rolling section detection** - `b448aa8` (feat)

**Plan metadata:** committed after this SUMMARY is written.

## Files Created/Modified
- `config/settings.py` - adds `data_processed_dir`, `chroma_db_dir`
- `src/metadata.py` - document_id, year fallback, section detection, metadata builder
- `src/preprocessing.py` - de-hyphenation and whitespace normalization
- `src/chunking.py` - per-page RecursiveCharacterTextSplitter chunking with metadata passthrough
- `src/pdf_loader.py` - read-only PyMuPDF discovery/extraction, scan detection, rolling section
- `scripts/ingest_documents.py` - offline ingestion CLI
- `tests/test_settings.py`, `tests/test_pdf_loader.py`, `tests/test_metadata.py`, `tests/test_ingest_documents.py`

## Decisions Made
- Used fixed output filenames under the configured output root so untrusted PDF names cannot steer writes (T-02-03).
- Kept OCR out of scope; only flagging scanned pages per KB-02.
- Left the stale `vectorstore/` references in ROADMAP Phase 3 / PROJECT.md untouched, to be corrected at Phase 3 planning (per plan).

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
- One test assertion assumed sort order by filename across nested dirs; corrected to assert `sorted(found)` because ordering is by full path. No product code change.

## User Setup Required
None - ingestion is fully offline and needs no API key.

## Next Phase Readiness
- Processed chunks ready for Phase 3 ChromaDB indexing at `data/chroma_db/`.
- Verification: 22 targeted tests pass; `--dry-run` reports 34 PDFs under `data/raw/`.

---
*Phase: 02-knowledge-base-processing*
*Completed: 2026-12-14*

## Self-Check: PASSED
