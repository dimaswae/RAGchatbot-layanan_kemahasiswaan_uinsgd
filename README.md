# UIN Student Assistant

RAG Chatbot Layanan Akademik & Kemahasiswaan UIN Sunan Gunung Djati Bandung.

## Directory Structure

```text
├── app.py                     # Streamlit entry-point (placeholder until Phase 5)
├── config/                    # Environment-backed configuration (settings.py)
├── data/
│   ├── raw/                   # Source PDFs (akademik, kemahasiswaan, beasiswa, administrasi)
│   ├── processed/             # Extracted & cleaned document artifacts
│   └── evaluation/            # Ground-truth evaluation datasets
├── vectorstore/               # Local ChromaDB persistence
├── src/                       # Core RAG pipeline modules (Phases 2-4)
├── evaluation/results/        # Evaluation outputs (Phase 6)
├── scripts/                   # CLI utilities & setup verification
├── tests/                     # Pytest suite
├── .env.example               # Environment variable template
└── requirements.txt           # Pinned active dependencies
```

## Setup

1. Create a Python 3.11–3.13 virtual environment and install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

2. Configure environment variables:

```powershell
Copy-Item .env.example .env
# Edit .env and set your real GOOGLE_API_KEY
```

## Knowledge Base Ingestion

Place the official source PDFs under the category folders before running ingestion:

```text
data/raw/akademik/         data/raw/beasiswa/
data/raw/kemahasiswaan/    data/raw/administrasi/
```

Originals are never modified — ingestion only reads them. Generated output is written to
`data/processed/chunks/chunks.jsonl` (UTF-8 chunk records) and
`data/processed/ingestion_report.json` (document/chunk counts, failures, scanned pages).
Scanned or image-only pages are listed under `scanned_pages` in the report rather than dropped.

Run ingestion (offline, no API key needed):

```powershell
.venv\Scripts\python.exe scripts\ingest_documents.py
```

Useful flags:

```powershell
# List discovered PDFs without writing anything
.venv\Scripts\python.exe scripts\ingest_documents.py --dry-run

# Override the default directories
.venv\Scripts\python.exe scripts\ingest_documents.py --source-dir data\raw --output-dir data\processed
```

Embedding and ChromaDB indexing are not part of this phase; they consume these chunk
records later.

## Verification

Run offline verification (Python version, directories, settings, package imports):

```powershell
.venv\Scripts\python.exe scripts\verify_setup.py --offline
```

Run live verification (also validates `GOOGLE_API_KEY` and initializes Gemini LLM & Embeddings):

```powershell
.venv\Scripts\python.exe scripts\verify_setup.py
```

Run unit tests:

```powershell
.venv\Scripts\pytest.exe tests\test_settings.py -v
```
