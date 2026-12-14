---
phase: 02-knowledge-base-processing
plan: 02
subsystem: knowledge-base
tags: [preprocessing, chunking, layout-artifacts, pymupdf, pytest]

requires:
  - phase: 02-knowledge-base-processing
    plan: 01
    provides: pdf_loader, preprocessing, chunking, metadata modules and ingestion CLI

provides:
  - Bahasa Indonesia text cleaning (line-wrap de-hyphenation, soft hyphens, page-number lines)
  - Separator-priority per-page chunking carrying chunk text, six metadata keys, and chunk_index
  - Repeated header/footer suppression and in-page Markdown table preservation

affects: [03-vector-indexing, 04-retrieval]

tech-stack:
  added: []
  patterns:
    - "Pure transform helpers stay side-effect free and argument-driven (no hardcoded chunk size/overlap)"
    - "Layout helpers return new dicts, never mutate caller page lists"
    - "Table detection failures degrade to plain page text instead of aborting extraction"

key-files:
  created:
    - tests/test_preprocessing.py
    - tests/test_chunking.py
  modified:
    - src/preprocessing.py
    - src/chunking.py
    - src/pdf_loader.py
    - tests/test_pdf_loader.py

key-decisions:
  - "Chunk records now include the split text under `text`; without it chunks.jsonl had no content for Phase 3 embedding"
  - "Running-line suppression threshold is count >= 2 and strictly more than half the pages, so unique body text is never dropped"
  - "Table Markdown is appended to the owning page's text and suppression runs last, keeping page counts unchanged"

patterns-established:
  - "clean_text order: de-hyphenate wraps -> drop soft hyphen -> drop standalone page numbers -> collapse spaces -> collapse 3+ newlines -> strip"
  - "chunk_page returns one record per split with `{**base_metadata, 'text', 'chunk_index'}` and never mutates base_metadata"
  - "load_pdf extracts/cleans, appends table Markdown, then suppresses repeated lines before returning"

requirements-completed: [KB-03]

actuals:
  tokens: 2848
  tasks: 3
  commits: 3
  plan_head_before: ea86c3565729468053ad08d888aacf8bebb811b8
  plan_head_after: a814604b95633b16562bd1aae1369d802babec88

duration: ~20min
completed: 2026-12-14
status: complete
---

# Phase 2 Plan 2: Bahasa Indonesia Preprocessing and Chunking Hardening Summary

**De-hyphenated and page-number-free cleaning, separator-priority chunk records that carry their text, and header/footer plus table handling in the read-only PDF loader**

## Performance

- **Duration:** ~20 min
- **Tasks:** 3
- **Files modified:** 6 (268 insertions, 5 deletions)

## Accomplishments
- `clean_text` now repairs line-wrap hyphenation (`pem-\nbangunan`), leaves `undang-undang` untouched, removes soft hyphens and standalone page-number lines, and preserves UTF-8 characters, dashes, and paragraph breaks; 1 MB inputs process in linear time.
- `chunk_page`/`chunk_document` honor `BAB`/`Pasal` separators before paragraph/sentence fallbacks, respect argument-supplied size/overlap, and emit records with the six metadata keys, `chunk_index`, and the chunk `text`.
- `load_pdf` appends detected tables as Markdown to their own page text and suppresses headers/footers repeated on more than half the pages, with graceful fallback when table detection raises.

## Task Commits

1. **Task 1: harden `clean_text`** - `69307c4` (feat)
2. **Task 2: configurable Bahasa Indonesia chunking** - `00dda56` (feat)
3. **Task 3: running-line suppression and table Markdown** - `a814604` (feat)

## Files Created/Modified
- `src/preprocessing.py` - page-number line removal added to the existing cleaning pipeline
- `src/chunking.py` - `keep_separator`, explicit `length_function`, per-chunk `text`, argument-only sizing
- `src/pdf_loader.py` - `page_tables_markdown`, `suppress_running_lines`, wired into `load_pdf`
- `tests/test_preprocessing.py` - six unit tests (hyphenation, reduplication, soft hyphen, page numbers, UTF-8, 1 MB)
- `tests/test_chunking.py` - six unit tests (separator priority, overlap offsets, blank/short text, metadata passthrough)
- `tests/test_pdf_loader.py` - seven added loader/helper tests (headers, unique lines, table Markdown, fallback, wiring, no mutation)

## Decisions Made
- Added the split `text` to chunk records (see Deviation 1) so `chunks.jsonl` is usable by Phase 3 embeddings.
- Suppression requires a line on at least 2 pages and strictly more than half, so a line on 1 of 3 pages survives.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Chunk records had no text content**
- **Found during:** Task 2
- **Issue:** Plan 02-01 built chunk records as `base_metadata + chunk_index` only. The split strings were discarded, so `chunks.jsonl` contained no document content and Phase 3 indexing would be impossible. This plan's Task 2 behavior tests (max length, overlap offsets) also require chunk text.
- **Fix:** `chunk_page` now emits `{**base_metadata, "text": piece, "chunk_index": ...}`; Task 2 test 4 asserts the key set including `text`.
- **Files modified:** `src/chunking.py`, `tests/test_chunking.py`
- **Commit:** `00dda56`

## Issues Encountered
- None beyond the deviation above.

## User Setup Required
None - all work is offline and uses only already-pinned dependencies.

## Next Phase Readiness
- Chunk records are ready for Phase 3 embedding: content plus all six metadata keys and `chunk_index`.
- Verification: `45 passed` across the full suite, including the plan 02-01 end-to-end ingestion tests.

---
*Phase: 02-knowledge-base-processing*
*Completed: 2026-12-14*

## Self-Check: PASSED
