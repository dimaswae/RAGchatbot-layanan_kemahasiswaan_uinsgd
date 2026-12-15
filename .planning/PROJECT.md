# UIN Student Assistant

**LLM-Based Student Services Chatbot Using Retrieval-Augmented Generation (RAG)**

## What This Is

UIN Student Assistant is a Bahasa Indonesia conversational chatbot designed to help active students of UIN Sunan Gunung Djati Bandung find accurate academic and student affairs (kemahasiswaan) information from official campus PDF documents. Instead of manually searching across 32+ scattered PDFs (academic calendars, academic handbooks, technical guidelines/juknis, scholarship guides, administrative regulations), students ask natural-language questions and receive grounded answers with explicit document name and page number citations.

## Core Value

"Every factual answer should be grounded in the available knowledge base, traceable to its source, and transparent when information is unavailable."

The project's primary value is not wrapping Gemini as a generic chatbot, but building a reliable, traceable retrieval pipeline that grounds responses in official campus documents, cites exact sources and page numbers, and refuses/falls back honestly when evidence is missing.

## Target Users

- **Primary:** Active UIN Sunan Gunung Djati Bandung students seeking academic schedules, administrative requirements, academic procedures, scholarships, and student services.
- **Secondary:** Development team (3 members, UAS Data Science Big Project) and academic evaluators managing the knowledge base, testing retrieval, and comparing LLM-Only vs. LLM+RAG performance.

## Requirements

### Validated

- **SETUP-01:** Modular repository structure and separation of concerns — Phase 1.
- **SETUP-02:** Python 3.13 virtual environment with active, pinned dependencies — Phase 1.
- **SETUP-03:** `.env`-backed Gemini configuration with a live initialization check — Phase 1.

### Active

- **Conversational Chatbot (FR-01, FR-08):** Bahasa Indonesia Streamlit chat UI with session chat history, follow-up question support, new conversation reset, loading indicators, and error handling.
- **PDF Knowledge Base Ingestion (FR-02, FR-03):** Separate offline ingestion pipeline using PyMuPDF (`fitz`) to extract text per page from 32+ official PDFs across `akademik/`, `kemahasiswaan/`, `beasiswa/`, and `administrasi/`, detect scanned PDFs (flag/OCR support), clean text, and split via `RecursiveCharacterTextSplitter` (initial 1000 chars / 150 overlap) while preserving metadata (`document_id`, `source`, `category`, `year`, `page`, `section`).
- **Vector Storage & Deduplication (FR-04):** Google Generative AI Embeddings stored in persistent local ChromaDB (`vectorstore/`), preventing duplicate indexing on unchanged documents and supporting document updates/deletions by source identity.
- **RAG Retrieval & Grounded Generation (FR-05, FR-06, FR-07):** Top-K (default 4) semantic similarity search with configurable relevance threshold, context construction, Gemini API generation via `langchain-google-genai`, strict domain system prompt, explicit source + page citations, and fallback when context is insufficient.
- **Evaluation & Experimental Comparison:** 40–50 curated evaluation questions (`questions.json`, `ground_truth.json`), side-by-side Experiment A (LLM Only) vs. Experiment B (LLM + RAG) evaluation across Answer Relevance, Faithfulness, Context Precision, Context Recall, and Response Time, with CSV/JSON export and charts.

### Out of Scope

- Student login/authentication or personal student database integration (grades, private records).
- Direct scholarship registration, administrative letter submission, or payment transactions.
- WhatsApp integration, voice assistant, native mobile app, or real-time campus website sync.
- Fine-tuning LLM models.
- Admin web dashboard for document management (MVP uses local folders + CLI scripts).

## Technical Constraints & Decisions

- **Language & Stack:** Python (`venv`), Streamlit, Google Gemini API via `langchain-google-genai` (no deprecated packages), PyMuPDF, LangChain Text Splitters, ChromaDB (persistent local), `python-dotenv`.
- **Architecture:** Strict separation between offline indexing scripts (`scripts/build_knowledge_base.py`, `update_knowledge_base.py`, `inspect_knowledge_base.py`) and runtime Streamlit chatbot (`app.py` + `src/`). Never re-index all 32 PDFs on app startup.
- **Data Integrity:** Original PDFs in `data/raw/` must never be modified. Never fabricate academic documents, evaluation datasets, or test results.
- **Security:** API keys stored in `.env` (gitignored), `.env.example` provided.

## Key Milestones / Phases (from PRD)

1. **Phase 1 — Project Setup:** Repo structure, Python venv, dependencies, Gemini API config, `.env.example`, `.gitignore`.
2. **Phase 2 — Knowledge Base Processing:** PDF inspection, PyMuPDF per-page extraction, scan detection, preprocessing, chunking, metadata attachment.
3. **Phase 3 — Vector Database:** Embedding configuration, persistent ChromaDB storage, deduplication, CLI build/update/inspect scripts.
4. **Phase 4 — RAG Pipeline:** Query embedding, semantic retrieval, threshold/fallback validation, context construction, Gemini grounded generation, citations, conversation memory.
5. **Phase 5 — User Interface:** Streamlit app (`app.py`), welcome screen with sample prompts, chat history, source reference display, loading/error states.
6. **Phase 6 — Testing & Evaluation:** 40–50 question dataset, retrieval & answer quality tests, LLM-Only vs. LLM+RAG experiment, metrics & visualizations.
7. **Phase 7 — Finalization:** Bug fixes, comprehensive README, demo & scientific poster preparation.

---
*Last updated: 2026-12-15 after Phase 7 finalization*
