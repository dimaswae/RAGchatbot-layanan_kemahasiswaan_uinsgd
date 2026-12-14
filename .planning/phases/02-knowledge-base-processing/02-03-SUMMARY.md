---
phase: 02-knowledge-base-processing
plan: 03
subsystem: knowledge-base
tags: [gitignore, documentation, env-example, readme, policy-tests]

requires:
  - phase: 02-knowledge-base-processing
    plan: 02
    provides: ingestion CLI with --dry-run/--source-dir/--output-dir and processed output layout

provides:
  - .gitignore rules keeping source PDFs, chunk artifacts, and the Chroma directory out of git
  - tracked data/processed/chunks/.gitkeep and data/chroma_db/.gitkeep placeholders
  - documented DATA_PROCESSED_DIR and CHROMA_DB_DIR storage variables
  - README Knowledge Base Ingestion section (D-06)

affects: [03-vector-indexing, 04-retrieval]

actuals:
  tokens: 3150
  tasks: 2
  commits: 2
  plan_head_before: 2600d6d
  plan_head_after: ec7481d

tech-stack:
  added: []
  patterns:
    - "Generated directories are ignored as `dir/*` with a `!dir/.gitkeep` negation, extending the Phase 1 convention"
    - "git-ignore policy is proven behaviorally with git check-ignore rather than by reading .gitignore text"

key-files:
  created:
    - data/processed/chunks/.gitkeep
    - data/chroma_db/.gitkeep
  modified:
    - .gitignore
    - .env.example
    - README.md
    - tests/test_setup_policy.py

key-decisions:
  - "D-05 overrides the 02-PATTERNS.md suggestion to keep PDFs tracked: data/raw/*/* is ignored, changing no already-tracked file"
  - "Placeholders use the existing `dir/*` + `!dir/.gitkeep` convention so empty output dirs survive a clone"

patterns-established:
  - "Phase-scoped ignore blocks are appended to the existing 'Generated data & vectorstore' section, no new section header"

requirements-completed: [KB-01]

coverage:
  - id: D1
    description: "Source PDFs and generated artifacts are gitignored while .gitkeep placeholders are not"
    requirement: KB-01
    verification:
      - kind: unit
        ref: tests/test_setup_policy.py#test_phase_two_source_and_generated_paths_are_ignored
        status: pass
    human_judgment: false
  - id: D2
    description: ".env.example documents DATA_PROCESSED_DIR and CHROMA_DB_DIR"
    requirement: KB-01
    verification:
      - kind: command
        ref: "PowerShell regex check for both variables (plan Task 2 verify)"
        status: pass
    human_judgment: false
  - id: D3
    description: "README documents PDF placement and the ingestion CLI (D-06)"
    requirement: KB-01
    verification:
      - kind: command
        ref: "PowerShell regex check for '## Knowledge Base Ingestion' and ingest_documents.py"
        status: pass
    human_judgment: false

duration: ~12min
completed: 2026-12-14
status: complete
---

# Phase 2 Plan 3: Repository Hygiene and Ingestion Documentation Summary

**Source PDFs, chunk artifacts, and the Chroma directory now stay out of git behind tracked `.gitkeep` placeholders, with storage variables documented and a README section that tells users where to put PDFs and how to run the offline ingestion CLI**

## Performance

- **Duration:** ~12 min
- **Tasks:** 2
- **Files modified:** 6 (2 created, 4 modified)

## Accomplishments

- `.gitignore` now ignores `data/raw/*/*`, `data/processed/chunks/*`, `data/processed/ingestion_report.json`, and `data/chroma_db/*`, each generated directory keeping a `!…/.gitkeep` negation (D-03, D-05).
- `data/processed/chunks/.gitkeep` and `data/chroma_db/.gitkeep` exist and are tracked, so a fresh clone keeps both output directories.
- `tests/test_setup_policy.py` proves the rules behaviorally: `git check-ignore` exits 0 for a sample PDF, `chunks.jsonl`, `ingestion_report.json`, and `chroma.sqlite3`; exits 1 for all three `.gitkeep` placeholders. Phase 1 policy assertions still pass (4 passed).
- `.env.example` documents `DATA_PROCESSED_DIR=data/processed` and `CHROMA_DB_DIR=data/chroma_db` next to `DATA_RAW_DIR`.
- `README.md` gained a `## Knowledge Base Ingestion` section: category folder layout, originals-never-modified note, output paths, the `scripts\ingest_documents.py` command, `--dry-run`, `--source-dir`/`--output-dir`, and `scanned_pages` reporting.

## Task Commits

1. **Task 1: Extend .gitignore and add placeholders plus git-ignore policy tests** - `a5a1d4b` (feat)
2. **Task 2: Document storage settings in .env.example and ingestion workflow in README** - `ec7481d` (docs)

**Plan metadata:** committed after this SUMMARY is written.

## Files Created/Modified

- `.gitignore` - Phase 2 ignore block with `.gitkeep` negations
- `data/processed/chunks/.gitkeep`, `data/chroma_db/.gitkeep` - tracked placeholders
- `tests/test_setup_policy.py` - `test_phase_two_source_and_generated_paths_are_ignored`
- `.env.example` - `DATA_PROCESSED_DIR`, `CHROMA_DB_DIR`
- `README.md` - `## Knowledge Base Ingestion` section

## Decisions Made

- D-05 wins over the `02-PATTERNS.md` "keep PDFs tracked" note; no tracked file changed because no PDF was ever committed (`git ls-files "*.pdf"` is empty).
- Ignore rules were appended to the existing "Generated data & vectorstore" block instead of a new section header, matching the current file's shape.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- Nested `powershell -Command "…"` from an already-PowerShell shell stripped `$variables`, making the first Task 2 verification run vacuous. Re-ran the same checks directly in the current shell; they passed.

## User Setup Required

None - both source-file placement (`data/raw/<category>/`) and `scripts\ingest_documents.py` are already in place; `--dry-run` reports 34 PDFs.

## Threat Flags

None - changes are ignore rules and documentation; no new network, auth, or data-access surface.

## Next Phase Readiness

- D-05 satisfied: PDFs and generated artifacts cannot be committed by accident; placeholders keep directories.
- Full suite: `46 passed`. Chroma indexing (Phase 3) writes to the now-ignored `data/chroma_db/`.

---

*Phase: 02-knowledge-base-processing*
*Completed: 2026-12-14*

## Self-Check: PASSED
