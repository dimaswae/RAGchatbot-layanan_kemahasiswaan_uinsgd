# Technology Stack

**Project:** UIN Student Assistant (RAG Chatbot Layanan Kemahasiswaan UIN SGD Bandung)  
**Researched:** 2026-12-13  
**Python Requirement:** Python **3.11 – 3.13** (`>=3.11` required by `langchain-google-genai >= 4.5` and `pymupdf >= 2.0`)

---

## Recommended Stack

### Core LLM & Embeddings
| Package | Recommended Version | Purpose | Why (2026 Status) |
|---|---|---|---|
| `langchain-google-genai` | `>=4.6.0` | Gemini chat & embedding integration (`ChatGoogleGenerativeAI`, `GoogleGenerativeAIEmbeddings`) | Rewritten in v4.0+ on top of Google's unified `google-genai` SDK; drops legacy `google-ai-generativelanguage` SDK. |
| `langchain-core` | `>=1.9.0` | Prompt templates, `Document` schema, runnables | Lightweight core primitives without pulling deprecated `langchain-community` bloat. |

### Vector Database & Text Processing
| Package | Recommended Version | Purpose | Why (2026 Status) |
|---|---|---|---|
| `chromadb` | `>=1.5.9` | Local persistent vector database (`PersistentClient`) | Native SQLite/HNSW local persistence, metadata `where` filtering, and native `upsert`/`delete` by metadata. |
| `langchain-chroma` | `>=1.2.0` | Official LangChain `Chroma` vectorstore wrapper | Replaces deprecated `langchain_community.vectorstores.Chroma`. |
| `pymupdf` | `>=2.2.0` | Fast per-page PDF text extraction & scan detection | Major 2.x branch; lazy-loading fixes in 2.1+, improved multi-column `sort=True`, built-in OCR `TextPage` support. |
| `langchain-text-splitters` | `>=1.2.0` | `RecursiveCharacterTextSplitter` chunking | Clean standalone package for splitting extracted pages while preserving metadata. |

### Frontend & Configuration
| Package | Recommended Version | Purpose | Why (2026 Status) |
|---|---|---|---|
| `streamlit` | `>=1.68.0` | Conversational web UI (`st.chat_message`, `st.chat_input`, `st.session_state`) | Rapid Python-only UI with native chat primitives and `@st.cache_resource` for vectorstore/LLM reuse. |
| `python-dotenv` | `>=1.2.4` | Load `.env` config (`GEMINI_API_KEY`, model IDs, thresholds) | Keeps secrets and model configuration decoupled from code. |

---

## Model Selection & Deprecations (Critical)

> **Avoid Retired/Deprecated Models:** Older model IDs mentioned in pre-2026 tutorials will fail or silently reroute.

| Role | Recommended Model ID | Status (Dec 2026) | Notes |
|---|---|---|---|
| **Chat LLM (Default)** | `gemini-3.5-flash-lite` | **Active / Recommended** | Low-latency, cost-efficient default for RAG Q&A. Configure via `GEMINI_MODEL` env var. |
| **Chat LLM (Higher Reasoning)** | `gemini-3.8-flash` | **Active** | Flagship Flash model (1M input / 65K output tokens); use if complex multi-document synthesis is needed. |
| **Chat LLM (Avoid)** | `gemini-2.5-flash` | **Deprecated** | Automatically rerouted to `gemini-3.5-flash-lite` as of Dec 2026; uses legacy `thinking_budget` instead of `thinking_level`. |
| **Embeddings (Recommended)** | `gemini-embedding-001` | **Active (GA)** | Text-only embedding model (2,048 token limit, 128–3072 dims; default `3072`, Matryoshka options `768`/`1536`). Supports `task_type`. |
| **Embeddings (Alternative)** | `gemini-embedding-2` | **Active (GA)** | Multimodal (8,192 token limit, auto-normalized Matryoshka dims), but **does not support `task_type`**. Vector space is incompatible with `gemini-embedding-001`. |
| **Embeddings (Avoid)** | `text-embedding-004` / `embedding-001` | **Shut Down** | `text-embedding-004` was retired **January 14, 2026** and returns `404 Not Found`. |

---

## Integration Patterns & Avoiding Pitfalls

### 1. `langchain-google-genai` (4.6.x)
* **API Key:** Set `GOOGLE_API_KEY` or pass `google_api_key=...` explicitly (if using `GEMINI_API_KEY` in `.env`, pass it explicitly to both classes so there is no ambiguity).
* **Grounded Chat Config:** Use low `temperature` (`0.1`–`0.2`), explicit `timeout` (e.g., `30.0`), and `max_retries=2`. For Gemini 3+ models, use `thinking_level="low"` (do **not** pass `thinking_budget=0`, which older models used).
* **Asymmetric Retrieval Embeddings:** With `gemini-embedding-001`, instantiate **two** embedding objects sharing the same `model` and `output_dimensionality` (e.g., `768` or `3072`):
  * Ingestion: `GoogleGenerativeAIEmbeddings(model="gemini-embedding-001", google_api_key=key, task_type="RETRIEVAL_DOCUMENT", output_dimensionality=768)`
  * Query time: `GoogleGenerativeAIEmbeddings(model="gemini-embedding-001", google_api_key=key, task_type="RETRIEVAL_QUERY", output_dimensionality=768)`
* **Dimension Lock:** Never change `output_dimensionality` or switch between `gemini-embedding-001` and `gemini-embedding-2` without deleting and rebuilding `vectorstore/`. Note: for `gemini-embedding-001` with dimensions `< 3072`, normalize vectors or rely on cosine distance (`hnsw:space="cosine"`), which is scale-invariant.

### 2. `chromadb` + `langchain-chroma`
* **Persistent Client + Cosine Metric:** Always set `collection_metadata={"hnsw:space": "cosine"}` on creation. Chroma defaults to `l2`, which breaks LangChain's `0.0–1.0` normalization in `similarity_search_with_relevance_scores()`.
  ```python
  import chromadb
  from langchain_chroma import Chroma

  client = chromadb.PersistentClient(path="./vectorstore")
  vector_store = Chroma(
      client=client,
      collection_name="uin_kemahasiswaan",
      embedding_function=query_embeddings,
      collection_metadata={"hnsw:space": "cosine"},
  )
  ```
* **Score Interpretation:**
  * `similarity_search_with_relevance_scores(query, k=4, filter=...)` → returns `0.0–1.0` (**higher = more relevant**; easy to apply `score >= threshold`).
  * `similarity_search_with_score(query, k=4, filter=...)` → returns cosine distance `0.0–2.0` (**lower = closer**).
* **Metadata Filtering:** Pass `filter={"category": "beasiswa"}` or compound filters `filter={"$and": [{"category": "akademik"}, {"year": 2025}]}`.
* **Deduplication, Upsert & Delete-by-Source:**
  * Generate deterministic chunk IDs (e.g., `hashlib.sha256(f"{document_id}:{page}:{chunk_idx}".encode()).hexdigest()`).
  * `vector_store.add_documents(documents=chunks, ids=ids)` performs an **upsert** in Chroma (updates matching IDs instead of duplicating).
  * Because `vector_store.delete()` in LangChain only accepts `ids`, delete stale chunks when a PDF is updated or removed by calling the underlying Chroma collection directly before re-upserting:
    ```python
    vector_store._collection.delete(where={"source": source_filename})
    ```

### 3. `pymupdf` (`fitz`) PDF Extraction & Scan Detection
* **Primary Import:** `import pymupdf` (legacy `import fitz` remains an alias).
* **Per-Page Extraction & Page Numbers:** Open via context manager `with pymupdf.open(path) as doc:`, iterate `enumerate(doc, start=1)` so stored metadata `page` is **1-indexed** for human citations. Use `page.get_text("text", sort=True)` to respect multi-column reading order.
  * *v2.x warning:* Do not pass invalid/typo option strings to `get_text()`; PyMuPDF 2.x raises errors immediately rather than silently falling back.
* **Detecting Scanned / Image-Only PDFs:** Check both extracted character density and image presence per page:
  ```python
  text = page.get_text("text", sort=True).strip()
  has_images = len(page.get_images()) > 0  # or check block[6] == 1 in page.get_text("blocks")
  is_scanned_page = len(text) < 30 and has_images
  ```
  Flag scanned pages/documents in ingestion logs (and optionally fall back to `tp = page.get_textpage_ocr(); text = page.get_text(textpage=tp)` if Tesseract/RapidOCR is installed, or exclude/report them cleanly so silent empty chunks aren't indexed).

### 4. `streamlit` Chat UI
* **Resource Caching:** Decorate vectorstore, embedding client, and LLM initialization with `@st.cache_resource` so ChromaDB and HTTP clients persist across reruns. **Never** run PDF extraction/indexing inside `app.py`.
* **Session State & Reruns:** Store chat turns in `st.session_state.messages` (`role`, `content`, `sources`) and render history before `st.chat_input(...)`. Provide a sidebar "Percakapan Baru" button that clears `st.session_state.messages` and calls `st.rerun()`.
* **Loading & Error Handling:**
  * Render `with st.chat_message("assistant"):` → `with st.spinner("Mencari informasi di dokumen resmi..."):` around the RAG call.
  * Wrap retrieval + Gemini calls in `try/except` to handle missing `.env` API keys, empty/unbuilt `vectorstore/`, network timeouts, and Gemini `429` rate limits using user-friendly `st.error(...)` / `st.warning(...)` messages without appending broken turns to `st.session_state.messages`.

---

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|---|---|---|---|
| Gemini SDK | `langchain-google-genai >= 4.6` | `google-generativeai` (legacy) / `langchain-google-genai < 4.0` | Built on deprecated `google-ai-generativelanguage`; lacks Gemini 3.x parameter support. |
| Chroma Integration | `langchain-chroma >= 1.2` | `langchain_community.vectorstores.Chroma` | Deprecated community wrapper; lacks fixes and alignment with `chromadb 1.5.x`. |
| Embedding Model | `gemini-embedding-001` | `text-embedding-004` | `text-embedding-004` was shut down Jan 14, 2026 (404 errors). |
| PDF Parser | `pymupdf >= 2.2` | `pypdf` / `pdfplumber` | PyMuPDF is significantly faster across 32+ multi-page PDFs and provides native scan/image detection + optional OCR. |

---

## Installation

```bash
# Create virtual environment (Python 3.11+)
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1

pip install -U \
  "langchain-google-genai>=4.6.0" \
  "langchain-core>=1.9.0" \
  "langchain-chroma>=1.2.0" \
  "langchain-text-splitters>=1.2.0" \
  "chromadb>=1.5.9" \
  "pymupdf>=2.2.0" \
  "streamlit>=1.68.0" \
  "python-dotenv>=1.2.4"
```

---

## Sources

- [PyPI / LangChain Google GenAI (v4.6.0, Python >=3.11, google-genai SDK)](https://pypi.org/project/langchain-google-genai/)
- [Google Gemini API Models & Deprecations (`gemini-3.5-flash-lite`, `gemini-3.8-flash`, `gemini-2.5-flash` deprecation, `text-embedding-004` Jan 2026 shutdown)](https://ai.google.dev/gemini-api/docs/models)
- [Google Gemini API Embeddings (`gemini-embedding-001` vs `gemini-embedding-2`, `task_type`, `output_dimensionality`)](https://ai.google.dev/gemini-api/docs/embeddings)
- [PyPI `langchain-chroma` (v1.2.0) & `chromadb` (v1.5.9)](https://pypi.org/project/langchain-chroma/)
- [ChromaDB Docs (`PersistentClient`, `upsert`, `delete(where=...)`, `hnsw:space`)](https://docs.trychroma.com/)
- [PyMuPDF Docs & PyPI (v2.2.0, `get_text`, `get_textpage_ocr`, Python >=3.11)](https://pymupdf.readthedocs.io/)
- [Streamlit Docs & PyPI (v1.68.0, `st.chat_message`, `st.chat_input`, `st.cache_resource`)](https://docs.streamlit.io/)
- [PyPI `langchain-text-splitters` (v1.2.0) & `python-dotenv` (v1.2.4)](https://pypi.org/project/langchain-text-splitters/)
