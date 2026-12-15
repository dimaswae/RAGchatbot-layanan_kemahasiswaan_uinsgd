# Phase 7 — Finalization Processing

## Locked Decisions (non-negotiable)

- **D-01**: All existing tests must pass before finalization; no new test categories introduced without review.
- **D-02**: Bug fixes from earlier phases must be resolved and verified; no known open bugs block finalization.
- **D-03**: Documentation must be updated to reflect all changes across phases 1-6; docstrings, README, and inline comments current.
- **D-04**: Demo or science poster materials must be prepared; at minimum a one-page summary and slide deck outline.
- **D-05**: `data/chroma_db/` directory persistence honored from earlier phases; vector database not rebuilt from scratch.
- **D-06**: Gemini API key remains in `.env` only, never hardcoded; all evaluation code runs offline.
- **D-07**: `evaluation/results/` from Phase 6 is included in final delivery artifacts; comparison charts and metrics persisted.
- **D-08**: `src/chatbot.py` and `src/retriever.py` remain functional and unmodified during finalization (no breaking changes).

## Requirement IDs (MUST all be covered)

- EVAL-04: All tests from Phases 1-6 pass; `pytest tests/ -q` returns zero failures.
- EVAL-05: Zero open bugs tagged with `bug_tracker` label; all resolved or documented as known-knowns.
- EVAL-06: Documentation build succeeds (`mkdocs build` or equivalent); no broken links or missing references.
- EVAL-07: Demo/sci poster materials compiled; at minimum a one-page project summary and slide deck skeleton.

## Context overrides (recorded, not defects)

- D-01..D-03 carry over from Phase 6; testing and evaluation integrity preserved.
- D-04 (demo materials) is new for Phase 7; no prior phase decision conflicts.
- D-05 (chroma_db persistence) carry-over from Phases 3-6; vector store not rebuilt.
- D-06 (Gemini in .env only) carry-over from Phases 3-6; unchanged.
- D-07 (evaluation results inclusion) carry-over from Phase 6; `evaluation/results/` directory contents persisted.
- Source PDFs under `data/raw/**` remain gitignored with `!data/raw/*/.gitkeep` negation (D-03, carry-over from Phases 2+3+4+5+6).
- Evaluation results from Phase 6 must not contain raw uncalibrated scores (D-08 carry-over).