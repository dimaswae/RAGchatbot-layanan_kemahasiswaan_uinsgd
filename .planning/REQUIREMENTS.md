# Requirements: UIN Student Assistant

**Defined:** 2026-12-13  
**Source:** [PRD.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/PRD.md)  
**Core Value:** Every factual answer must be grounded in the available knowledge base, traceable to its source (document + page), and transparent when information is unavailable.

---

## v1 Requirements (MVP)

### Project Setup & Configuration (Phase 1)

- [ ] **SETUP-01**: Modular repository structure (`config/`, `data/raw/{akademik,kemahasiswaan,beasiswa,administrasi}/`, `data/processed/`, `data/evaluation/`, `vectorstore/`, `src/`, `evaluation/`, `scripts/`, `tests/`) with clear separation of concerns (no monolith in `app.py`).
- [ ] **SETUP-02**: Python `venv` environment (Python 3.11–3.13) with pinned dependencies in `requirements.txt` using active packages (`langchain-google-genai>=4.6.0`, `langchain-chroma>=1.2.0`, `chromadb>=1.5.9`, `langchain-text-splitters>=1.2.0`, `pymupdf>=2.2.0`, `streamlit>=1.68.0`, `python-dotenv>=1.2.4`).
- [ ] **SETUP-03**: Centralized configuration (`config/settings.py`) loading `GOOGLE_API_KEY`, Gemini chat model (e.g., `gemini-3.5-flash-lite`), embedding model (`gemini-embedding-001`), chunk size/overlap, Top-K, and retrieval threshold from `.env`, with `.env` gitignored and `.env.example` provided.

### Knowledge Base Processing (Phase 2)

- [ ] **KB-01 (FR-02)**: Multi-PDF loader using PyMuPDF (`pymupdf`) that processes each PDF independently, extracts text per 1-indexed PDF page, preserves original PDFs in `data/raw/` untouched, and never crashes on a single failed PDF.
- [ ] **KB-02 (FR-02)**: Scanned/image-only PDF detection (`len(text) < 30` and images present), flagging unextractable pages/documents and providing optional OCR fallback rather than silently skipping them.
- [ ] **KB-03 (FR-02, FR-03)**: Text preprocessing & cleaning (removing noise/artifacts, de-hyphenating line breaks, preserving paragraph/section boundaries and tables where possible) and chunking via `RecursiveCharacterTextSplitter` (configurable `chunk_size=1000`, `chunk_overlap=150`, Bahasa Indonesia/legal-friendly separators).
- [ ] **KB-04 (FR-02, FR-03)**: Accurate metadata attachment to every chunk (`document_id`, `source`, `category`, `year` or `"unknown"`, `page` matching PDF page, `section`), without fabricating missing metadata.

### Vector Database & Indexing Pipeline (Phase 3)

- [ ] **VEC-01 (FR-04)**: Google Generative AI Embeddings (`gemini-embedding-001`) configured with `task_type="RETRIEVAL_DOCUMENT"` for indexing and `task_type="RETRIEVAL_QUERY"` for runtime queries, with consistent `output_dimensionality`.
- [ ] **VEC-02 (FR-04)**: Persistent local ChromaDB (`vectorstore/`) configured with `hnsw:space="cosine"` so relevance scores are well-defined in `[0, 1]`.
- [ ] **VEC-03 (FR-04)**: Idempotent indexing & deduplication (deterministic chunk IDs / file hash tracking) so unchanged PDFs are not re-indexed, plus support for updating or deleting chunks by `source` identity.
- [ ] **VEC-04 (NFR)**: Standalone CLI scripts (`scripts/build_knowledge_base.py`, `scripts/update_knowledge_base.py`, `scripts/inspect_knowledge_base.py`) decoupled from Streamlit startup so the app never re-indexes all 32 PDFs on launch.

### RAG Pipeline & Grounded Generation (Phase 4)

- [ ] **RAG-01 (FR-05)**: Query embedding and Top-K semantic retrieval (default `K=4`) from persistent ChromaDB, retaining full source/page/section metadata on retrieved chunks.
- [ ] **RAG-02 (FR-05, NFR)**: Empirically calibrated, configurable similarity/relevance threshold that detects insufficient/irrelevant retrieval and triggers an honest fallback rather than forcing a hallucinated answer.
- [ ] **RAG-03 (FR-06, Sec 7)**: Custom Bahasa Indonesia system prompt for UIN Student Assistant enforcing: campus domain boundaries, strict context grounding, no fabricated dates/rules/procedures, explicit fallback when unavailable, surfacing both sources on conflicting documents, no student PII, and polite out-of-domain refusal.
- [ ] **RAG-04 (FR-07)**: Source citation extraction & formatting displaying only documents and exact page numbers actually used in the answer (plus section/supporting snippet when available).
- [ ] **RAG-05 (FR-08)**: Session conversation memory supporting follow-up questions (via standalone query rewriting) without letting chat history override retrieved academic facts or leak across sessions.

### User Interface (Phase 5)

- [ ] **UI-01 (Sec 8.1, FR-01)**: Clean, modern Streamlit chat interface (`app.py`) with header ("UIN Student Assistant"), subtitle ("Asisten Informasi Akademik dan Kemahasiswaan"), chat message area, chat input, send button, and "New Chat" button to reset session history.
- [ ] **UI-02 (Sec 8.2)**: Welcome screen ("Selamat Datang di UIN Student Assistant") with description and clickable/suggested sample questions (clearly treated as interaction suggestions, not verified answers).
- [ ] **UI-03 (Sec 8.3, FR-01, NFR)**: Chat response rendering showing answer text, structured source references (document name + page number), clear not-found/fallback indicator, loading spinner during retrieval/generation, and graceful error messages (missing API key, unbuilt vectorstore, API timeout/rate limit) without exposing uncalibrated similarity scores.

### Testing & Evaluation (Phase 6)

- [ ] **EVAL-01 (Sec 11.2)**: Curated evaluation dataset (`evaluation/questions.json`, `evaluation/ground_truth.json`) of 40–50 questions across Akademik (10), Administrasi (10), Kalender Akademik (5–10), Beasiswa & Kemahasiswaan (10), and Ambiguous/Out-of-Domain (5–10), with ground truths verified from actual source PDFs (no fabricated data).
- [ ] **EVAL-02 (Sec 11.1)**: Reproducible experimental runner (`evaluation/evaluator.py`) comparing **Experiment A (LLM Only)** vs. **Experiment B (LLM + RAG)** on the exact same question set.
- [ ] **EVAL-03 (Sec 11.3)**: Measurement of Answer Relevance, Faithfulness, Context Precision, Context Recall, and Response Time, with documented human evaluation rubric (+ optional LLM-as-a-Judge), saving real results to CSV/JSON in `evaluation/results/` with comparison charts.

### Finalization & Deliverables (Phase 7)

- [ ] **FIN-01**: Unit and integration tests covering PDF extraction, chunking, metadata preservation, deduplication, retrieval fallback, and citation formatting.
- [ ] **FIN-02**: Bug fixes from evaluation/UAT and complete `README.md` documenting setup, `.env` configuration, knowledge base build scripts, running Streamlit, and evaluation commands.
- [ ] **FIN-03**: Demonstration readiness and scientific poster materials summarizing system architecture and verified experimental results.

---

## Out of Scope (Deferred / Excluded from MVP)

| Feature | Reason |
|---|---|
| Student login / authentication | Explicitly out of scope for MVP (PRD Sec 3.2) |
| Student database integration (grades, PII) | Privacy & out of scope (PRD Sec 3.2) |
| Direct scholarship registration / letter submission / payments | Transactional workflows out of scope (PRD Sec 3.2) |
| WhatsApp / Voice / Native Mobile App | Channel integrations deferred (PRD Sec 3.2) |
| LLM Fine-tuning | RAG-first architecture (PRD Sec 3.2) |
| Real-time campus website sync / Admin web dashboard | Local folder + CLI scripts sufficient for MVP (PRD Sec 3.1.E, 3.2) |

---

## Traceability

| Requirement | Phase | Acceptance Criteria |
|---|---|---|
| SETUP-01, SETUP-02, SETUP-03 | Phase 1: Project Setup | AC-01, AC-02 |
| KB-01, KB-02, KB-03, KB-04 | Phase 2: Knowledge Base Processing | AC-03, AC-04, AC-05 |
| VEC-01, VEC-02, VEC-03, VEC-04 | Phase 3: Vector Database | AC-06, AC-12 |
| RAG-01, RAG-02, RAG-03, RAG-04, RAG-05 | Phase 4: RAG Pipeline | AC-07, AC-08, AC-09, AC-10 |
| UI-01, UI-02, UI-03 | Phase 5: User Interface | AC-01, AC-09, AC-10, AC-11 |
| EVAL-01, EVAL-02, EVAL-03 | Phase 6: Testing & Evaluation | AC-13, AC-14 |
| FIN-01, FIN-02, FIN-03 | Phase 7: Finalization | All AC-01..AC-14 |

**Coverage:** 23/23 v1 requirements mapped to Phases 1–7.
