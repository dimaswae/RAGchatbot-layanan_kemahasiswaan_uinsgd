# Roadmap: UIN Student Assistant

**Overview:** 7-phase incremental build of UIN Student Assistant (Bahasa Indonesia RAG Chatbot for UIN Sunan Gunung Djati Bandung) using Python, PyMuPDF, LangChain, Google Gemini (`gemini-3.5-flash-lite` / `gemini-embedding-001`), persistent ChromaDB, and Streamlit.

## Phases

- [x] **Phase 1: Project Setup** — Modular directory structure, Python venv, pinned active dependencies, `.env` configuration, and Gemini API connectivity verification. (completed 2026-12-13)
- [ ] **Phase 2: Knowledge Base Processing** — PyMuPDF per-page PDF extraction, scanned PDF detection, text cleaning, Bahasa Indonesia-aware chunking, and metadata preservation.
- [ ] **Phase 3: Vector Database** — Google Generative AI embeddings, persistent cosine-space ChromaDB, deduplication/update by source, and standalone build/update/inspect CLI scripts.
- [ ] **Phase 4: RAG Pipeline** — Query embedding, Top-K retrieval, empirically calibrated fallback threshold, grounded Bahasa Indonesia prompt, source citation extraction, and session memory.
- [ ] **Phase 5: User Interface** — Modern Streamlit chat app with welcome screen, suggested prompts, chat history, structured source references, loading indicators, and error handling.
- [ ] **Phase 6: Testing & Evaluation** — 40–50 question ground-truth dataset, LLM-Only vs. LLM+RAG experiment runner, 5 evaluation metrics, human rubric + results visualization.
- [ ] **Phase 7: Finalization** — Comprehensive unit/integration tests, bug fixes, full README documentation, demo prep, and scientific poster materials.

---

## Phase Details

### Phase 1: Project Setup
**Goal:** Establish the modular repository layout, Python environment, centralized settings, and verified Gemini API connectivity.  
**Depends on:** Nothing (first phase)  
**Requirements:** SETUP-01, SETUP-02, SETUP-03  
**Success Criteria** (what must be TRUE):
1. Modular folders (`config/`, `data/raw/{akademik,kemahasiswaan,beasiswa,administrasi}/`, `data/processed/`, `data/evaluation/`, `vectorstore/`, `src/`, `evaluation/`, `scripts/`, `tests/`) exist with `.gitkeep`/package structure.
2. `requirements.txt` pins active, non-deprecated packages (`langchain-google-genai>=4.6.0`, `langchain-chroma>=1.2.0`, `chromadb>=1.5.9`, `langchain-text-splitters>=1.2.0`, `pymupdf>=2.2.0`, `streamlit>=1.68.0`, `python-dotenv>=1.2.4`).
3. `.env.example` documents all required environment variables, `.env` is gitignored, and `config/settings.py` loads configuration cleanly without hardcoded secrets.
4. A smoke test verifies `ChatGoogleGenerativeAI` and `GoogleGenerativeAIEmbeddings` initialization against the configured environment.

### Phase 2: Knowledge Base Processing
**Goal:** Build a resilient PDF ingestion and chunking pipeline that extracts per-page text, flags scanned PDFs, cleans formatting artifacts, and produces metadata-rich chunks.  
**Depends on:** Phase 1  
**Requirements:** KB-01, KB-02, KB-03, KB-04  
**Plans:** 3 plans
**Success Criteria** (what must be TRUE):
1. `src/pdf_loader.py` extracts text page-by-page (1-indexed) using `pymupdf` without modifying `data/raw/` and logs/isolates any failing PDF without crashing.
2. Scanned/image-only pages (`len(text) < 30` with images) are explicitly flagged for OCR rather than silently dropped.
3. `src/preprocessing.py` and `src/chunking.py` clean artifacts, de-hyphenate line wraps, and split per document via `RecursiveCharacterTextSplitter` (configurable `1000` / `150`).
4. Every chunk carries accurate `document_id`, `source`, `category`, `year` (or `"unknown"`), `page`, and `section` metadata, verified by unit tests.

Plans:
**Wave 1**
- [ ] 02-01-PLAN.md — End-to-end ingestion tracer: storage settings, PyMuPDF per-page loader, metadata, cleaning, chunking, JSONL CLI output

**Wave 2** *(blocked on Wave 1 completion)*
- [ ] 02-02-PLAN.md — Bahasa Indonesia preprocessing, per-page chunking, and layout-artifact hardening with unit tests
- [ ] 02-03-PLAN.md — Repo hygiene: gitignore for PDFs/artifacts, .env.example storage vars, README ingestion instructions

### Phase 3: Vector Database
**Goal:** Store document embeddings in persistent cosine-space ChromaDB with idempotent deduplication and standalone CLI management scripts decoupled from the UI.  
**Depends on:** Phase 2  
**Requirements:** VEC-01, VEC-02, VEC-03, VEC-04  
**Success Criteria** (what must be TRUE):
1. `src/embeddings.py` uses `gemini-embedding-001` with `task_type="RETRIEVAL_DOCUMENT"` for indexing and `task_type="RETRIEVAL_QUERY"` for querying.
2. `src/vectorstore.py` initializes persistent ChromaDB in `vectorstore/` with `hnsw:space="cosine"`.
3. `scripts/build_knowledge_base.py`, `scripts/update_knowledge_base.py`, and `scripts/inspect_knowledge_base.py` build, incrementally update/delete by `source`, and inspect the store without duplicating unchanged documents.
4. Running the chatbot app never triggers full knowledge base re-indexing.

### Phase 4: RAG Pipeline
**Goal:** Implement end-to-end semantic retrieval, calibrated fallback detection, grounded Bahasa Indonesia Gemini generation, accurate source citation, and safe conversation memory.  
**Depends on:** Phase 3  
**Requirements:** RAG-01, RAG-02, RAG-03, RAG-04, RAG-05  
**Success Criteria** (what must be TRUE):
1. `src/retriever.py` embeds queries, retrieves Top-K (`default=4`) chunks with relevance scores, and triggers fallback when scores fall below a calibrated threshold.
2. `src/prompts.py` enforces UIN Student Assistant rules (Bahasa Indonesia, strict context grounding, no fabrication, conflict disclosure, polite out-of-domain refusal).
3. `src/chatbot.py` and `src/response_handler.py` cite only sources/pages actually referenced in the generated answer and format them cleanly.
4. Follow-up questions are rewritten into standalone queries so conversation history supports multi-turn context without overriding retrieved academic facts.

### Phase 5: User Interface
**Goal:** Deliver a clean, responsive Streamlit chat application connected to the RAG engine with session history, welcome screen, citations, and graceful error states.  
**Depends on:** Phase 4  
**Requirements:** UI-01, UI-02, UI-03  
**Success Criteria** (what must be TRUE):
1. `app.py` launches cleanly with `streamlit run app.py`, displaying the "UIN Student Assistant" header/subtitle, welcome screen, and clickable sample questions.
2. Users can send Bahasa Indonesia questions, view loading indicators during retrieval/generation, see grounded answers with document + page references, and see clear fallback indicators when info is unavailable.
3. Session chat history persists across turns and resets cleanly via the "New Chat" button.
4. Missing API key, unbuilt `vectorstore/`, or Gemini API errors display informative messages without crashing or exposing raw uncalibrated scores.

### Phase 6: Testing & Evaluation
**Goal:** Curate a verified 40–50 question evaluation dataset and run the comparative Experiment A (LLM Only) vs. Experiment B (LLM + RAG) benchmark.  
**Depends on:** Phase 4 (can run in parallel with or after Phase 5)  
**Requirements:** EVAL-01, EVAL-02, EVAL-03  
**Success Criteria** (what must be TRUE):
1. `evaluation/questions.json` and `evaluation/ground_truth.json` contain 40–50 real, source-verified questions across all 5 PRD categories (no fabricated ground truths).
2. `evaluation/evaluator.py` runs both Experiment A (LLM Only) and Experiment B (LLM + RAG) on identical questions and logs Answer Relevance, Faithfulness, Context Precision, Context Recall, and Response Time.
3. Documented human evaluation rubric (+ optional LLM-as-a-Judge) and real experimental results are saved to `evaluation/results/` (CSV/JSON) with comparison charts.

### Phase 7: Finalization
**Goal:** Harden the codebase with tests, resolve evaluation-discovered bugs, complete documentation, and prepare demo and scientific poster deliverables.  
**Depends on:** Phase 5, Phase 6  
**Requirements:** FIN-01, FIN-02, FIN-03  
**Success Criteria** (what must be TRUE):
1. Full unit/integration test suite passes after final fixes.
2. `README.md` provides complete, verified setup, knowledge base indexing, Streamlit run, and evaluation instructions.
3. All bugs found during evaluation and UAT are resolved, and demonstration + scientific poster summaries/charts are ready.

---

## Progress

| Phase | Plans Complete | Status | Completed |
|---|---|---|---|
| 1. Project Setup | 1/1 | Complete    | 2026-12-13 |
| 2. Knowledge Base Processing | 0/3 | Planned | - |
| 3. Vector Database | 0/? | Not started | - |
| 4. RAG Pipeline | 0/? | Not started | - |
| 5. User Interface | 0/? | Not started | - |
| 6. Testing & Evaluation | 0/? | Not started | - |
| 7. Finalization | 0/? | Not started | - |
