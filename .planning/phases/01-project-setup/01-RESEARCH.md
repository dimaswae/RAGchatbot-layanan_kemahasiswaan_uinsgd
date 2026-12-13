# Phase 1 Research: Project Setup

**Phase:** 1 — Project Setup  
**Requirements:** SETUP-01, SETUP-02, SETUP-03  
**Sources:** [PRD.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/PRD.md), [STACK.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/research/STACK.md)

## 1. Repository State Audit

- **Current files:** Only `PRD.md` (untracked), `README.md` (1-line placeholder), `.git/`, and `.planning/`.
- **Python availability:** `python` / `py` did not resolve to an installed Python inside the sandboxed PATH. Phase 1 execution will verify Python 3.11–3.13 availability (checking user-space installs / `BypassSandbox` if needed) and create `.venv/`.

## 2. Exact Directory Structure (PRD Sec 10 + Testing)

```text
├── app.py                     # Minimal placeholder / entry point for Phase 5
├── requirements.txt           # Pinned active dependencies
├── .env.example               # Documented environment template
├── .gitignore                 # Excludes .env, .venv/, vectorstore/, __pycache__/
├── README.md                  # Initial setup & structure overview
├── config/
│   ├── __init__.py
│   └── settings.py            # Centralized env-backed Settings dataclass/object
├── data/
│   ├── raw/
│   │   ├── akademik/.gitkeep
│   │   ├── kemahasiswaan/.gitkeep
│   │   ├── beasiswa/.gitkeep
│   │   └── administrasi/.gitkeep
│   ├── processed/extracted_documents/.gitkeep
│   └── evaluation/.gitkeep
├── vectorstore/.gitkeep
├── src/
│   └── __init__.py
├── evaluation/
│   ├── __init__.py
│   └── results/.gitkeep
├── scripts/
│   └── verify_setup.py        # Phase 1 smoke test (config + Gemini LLM/Embeddings init)
└── tests/
    └── test_settings.py       # Unit tests for config/settings.py
```

## 3. Pinned Dependencies (`requirements.txt`)

- `langchain-google-genai>=4.6.0` (uses `google-genai` SDK; avoid deprecated `google-generativeai`)
- `langchain-core>=1.9.0`
- `langchain-chroma>=1.2.0` (avoid deprecated `langchain_community.vectorstores.Chroma`)
- `chromadb>=1.5.9`
- `langchain-text-splitters>=1.2.0`
- `pymupdf>=2.2.0`
- `streamlit>=1.68.0`
- `python-dotenv>=1.2.4`
- `pytest>=8.0.0` (for unit testing per PRD Sec 14 Rule 13)

## 4. Environment Variables (`.env.example` & `config/settings.py`)

- `GOOGLE_API_KEY` — Gemini API key (required at runtime; never hardcoded or committed)
- `GEMINI_CHAT_MODEL` — default `gemini-3.5-flash-lite`
- `GEMINI_EMBEDDING_MODEL` — default `gemini-embedding-001`
- `EMBEDDING_DIMENSIONS` — default `768`
- `CHUNK_SIZE` — default `1000`
- `CHUNK_OVERLAP` — default `150`
- `RETRIEVAL_TOP_K` — default `4`
- `RETRIEVAL_SCORE_THRESHOLD` — default `0.35` (initial configurable value; calibrated in Phase 4/6)
- `VECTORSTORE_DIR` — default `vectorstore`
- `DATA_RAW_DIR` — default `data/raw`
