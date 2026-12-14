# Phase 2: Knowledge Base Processing - Context

**Gathered:** 2026-12-13
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the offline PDF ingestion, cleaning, chunking, and metadata pipeline. It must preserve the official source PDFs while producing separate, reproducible processed artifacts for the later persistent ChromaDB indexing phase.
</domain>

<decisions>
## Implementation Decisions

### Storage topology and safety
- **D-01:** `data/raw/` is the default configurable source directory for the 32 official PDF documents. Preserve all originals byte-for-byte; the ingestion pipeline must be read-only with respect to source files. — **Reversibility:** costly — changing the source-root contract affects settings, CLI scripts, documentation, and future indexing.
- **D-02:** Keep generated extraction/chunk outputs under `data/processed/`, strictly separate from `data/raw/`. Create both directories if absent.
- **D-03:** Use persistent local ChromaDB storage at `data/chroma_db/`; create it if absent and keep it distinct from both raw and processed document areas. — **Reversibility:** costly — later indexing and retrieval scripts depend on the persisted location.
- **D-04:** Application settings must expose the PDF source directory; planners may add the necessary storage setting for `data/chroma_db/` while preserving the existing settings patterns.
- **D-05:** Do not commit source PDFs, generated processed artifacts, ChromaDB indexes, or other large binary files unless the user explicitly requires it. Add precise `.gitignore` rules that preserve only directory placeholders when needed.

### Documentation
- **D-06:** Update `README.md` with clear instructions for placing the source PDFs in `data/raw/` before running ingestion.

### the agent's Discretion
- Exact processed-artifact format, metadata manifest structure, and directory sub-layout may be selected after architecture inspection, provided originals remain unchanged and source/processed/index data remain separated.
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project requirements and roadmap
- `.planning/ROADMAP.md` — Phase 2 goal, success criteria, and dependency on Phase 1.
- `.planning/REQUIREMENTS.md` — KB-01 through KB-04 acceptance requirements.
- `.planning/PROJECT.md` — offline-indexing architecture, data-integrity requirement, and security constraints.

### Existing architecture
- `config/settings.py` — established immutable settings pattern and configurable `data_raw_dir`.
- `.env.example` — documented environment-variable contract.
- `.gitignore` — current generated-data exclusions to extend without exposing source PDFs.
- `README.md` — existing project layout and setup instructions to update.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `config.settings.Settings` / `get_settings()` — existing environment-backed storage configuration, including `data_raw_dir` resolved from `DATA_RAW_DIR`.
- `scripts/verify_setup.py` — existing CLI convention for validating directories and configuration.

### Established Patterns
- `data/raw/{akademik,kemahasiswaan,beasiswa,administrasi}/` already exists and contains the source-PDF collection.
- Generated artifacts use `.gitkeep` exceptions in `.gitignore`; retain that convention for new generated directories.
- The runtime Streamlit app remains separate from offline processing/indexing scripts.

### Integration Points
- Phase 2 modules belong in `src/` and consume the configured `data_raw_dir`.
- Future vector indexing must consume Phase 2 processed output and persist separately at `data/chroma_db/`.
</code_context>

<specifics>
## Specific Ideas

- Inspect the existing architecture and reuse its directory/configuration conventions before implementation.
- The current source tree already contains the intended raw-PDF collection; no document content may be altered by processing.
</specifics>

<deferred>
## Deferred Ideas

None — the persistent ChromaDB location is a cross-phase storage contract; its indexing implementation remains Phase 3 work.
</deferred>

---

*Phase: 2-Knowledge Base Processing*
*Context gathered: 2026-12-13*
