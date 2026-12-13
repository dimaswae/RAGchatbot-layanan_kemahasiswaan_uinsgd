# RAG Architecture Best Practices & Pitfalls: UIN Student Assistant

**Scope:** Bahasa Indonesia academic PDF RAG chatbot (32+ official campus PDFs; PyMuPDF + LangChain + ChromaDB + Google Gemini + Streamlit)
**Researched:** 2026-12-13
**Overall Confidence:** HIGH (verified against current LangChain, ChromaDB, PyMuPDF, Google Gemini API docs, and project [PRD.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/PRD.md))

---

## Executive Summary & Recommended Architecture

Keep a strict **offline-indexing / online-query** split so the 32+ PDFs are never re-parsed on Streamlit startup:

```text
[OFFLINE INDEXING CLI]
  PDFs (data/raw/<category>/)
    -> PyMuPDF page inspection + scan check (flag/OCR if scanned)
    -> Coordinate-aware cleaning (strip headers/footers, Markdown tables, de-hyphenate)
    -> Per-document, page-aware chunking + rich metadata (document_id, source, category, year, page, section)
    -> GoogleGenerativeAIEmbeddings (gemini-embedding-001, task_type="RETRIEVAL_DOCUMENT")
    -> Persistent ChromaDB (langchain_chroma.Chroma, hnsw:space="cosine", hash-based dedup)

[ONLINE CHATBOT RUNTIME]
  User Query + Chat History
    -> Standalone Query Rewriter (Gemini, isolated from answer facts)
    -> Query Embedding (gemini-embedding-001, task_type="RETRIEVAL_QUERY")
    -> ChromaDB similarity_search_with_relevance_scores(k=4) + calibrated threshold gate
         |-- [0 chunks pass threshold] -> Deterministic Bahasa Indonesia Fallback (no LLM call)
         +-- [>=1 chunks pass] -> Tag chunks [S1..Sk] with metadata (source, page, section, year)
                                -> Gemini (temperature=0.0-0.1, strict grounding + conflict rules)
                                -> Post-process cited tags [S#] -> Render Answer + ONLY Cited Sources
```

---

## 1. PDF Preprocessing & Chunking Pitfalls

### Critical Pitfalls

1. **Header/Footer & Page-Number Pollution (`page.get_text("text")`):**
   - *What goes wrong:* Naive full-page text extraction interleaves running headers (e.g., *"Pedoman Akademik UIN SGD"*), footers, and page numbers into paragraph middles, splitting sentences and corrupting embeddings.
   - *Mitigation:* Use `page.get_text("blocks")` with vertical coordinate filtering (e.g., excluding top/bottom margin bands verified across sample pages, or detecting blocks repeated identically on >50% of pages) — or use `pymupdf4llm.to_markdown(doc, header=False, footer=False)` when layout parsing behaves cleanly on your PDFs. Always inspect 5–10 representative campus PDFs before locking margin thresholds.

2. **Mangled Tables & Multi-Column Academic Layouts:**
   - *What goes wrong:* Academic calendars, UKT fee schedules, SKS credit tables, and curriculum matrices extracted via plain `get_text("text")` collapse columns into unreadable word soup. Splitting a table mid-row breaks key-value relationships.
   - *Mitigation:* Detect tables per page with PyMuPDF's `page.find_tables()` (or `pymupdf4llm` / `pdfplumber` fallback for complex bordered tables) and serialize each table as Markdown (`| col | col |`) kept intact inside a single chunk (do not split mid-table unless exceeding token limits; if split, repeat the Markdown header row in every sub-chunk). For two-column SK/guidelines, pass `sort=True` or block-level reading-order sorting.

3. **Silent Failure on Scanned PDFs (Official SK / Signed Letters):**
   - *What goes wrong:* Scanned decrees (*Surat Keputusan* / *Juknis* scans) return empty or near-empty strings (`""`) without raising an exception, silently leaving entire policies missing from the knowledge base.
   - *Mitigation:* Enforce per-page scan detection during ingestion:
     ```python
     def is_scanned_page(page, min_chars: int = 30) -> bool:
         text = page.get_text("text").strip()
         return len(text) < min_chars and len(page.get_images(full=False)) > 0
     ```
     Log and flag scanned files explicitly in an ingestion manifest (`data/processed/ingestion_report.json`). Render flagged pages at `dpi=300` via `page.get_pixmap(dpi=300)` and run Tesseract OCR with Bahasa Indonesia trained data (`lang="ind"`), or `ind+eng` for bilingual academic terms.

4. **Bahasa Indonesia Text & Structural Boundary Traps:**
   - *Line-break hyphenation:* PDF line wraps split Indonesian affixed words (`pem-\nbangunan`, `per-\nsyaratan`), breaking exact keyword/semantic matches. Fix with regex de-hyphenation (`re.sub(r"([a-zA-Z])-\n([a-zA-Z])", r"\1\2", text)`) while preserving intentional hyphenated reduplications (*kata ulang* like `undang-\nundang` -> check or normalize carefully, e.g., only join when no whitespace precedes `-` and context isn't a known reduplication, or inspect PDFs first).
   - *Document hierarchy:* Indonesian regulations organize rules under `BAB`, `Pasal`, `Ayat`, `Bagian`, and numbered lists (`1.`, `a.`). Use custom separators in `RecursiveCharacterTextSplitter` prioritizing `["\nBAB ", "\nPasal ", "\n## ", "\n\n", "\n", ". ", " ", ""]` so clauses stay whole.
   - *Acronyms & domain terms:* Campus PDFs heavily mix acronyms (`KRS`, `KHS`, `SKS`, `UKT`, `NIM`, `SK`, `MBKM`, `KKN`, `PKL`). Keep a light normalization map or glossary awareness—do **not** aggressively stem/lemmatize text stored in ChromaDB, as Gemini embeddings handle natural Indonesian syntax better unstemmed.

5. **Page Number Drift & Missing Section Metadata:**
   - *What goes wrong:* Merging a whole PDF into one string before chunking destroys page numbers. Alternatively, trusting printed footer numbers (e.g., Roman `iv` for preface vs Arabic `1` for Chapter 1) causes mismatches when users open the PDF viewer.
   - *Mitigation:* Extract and chunk **per page** (or track exact character offsets per 1-indexed PDF viewer page `page_num = idx + 1`). Track the latest detected heading (`BAB`/`Pasal`/bold uppercase header) as rolling `section` metadata across pages. Store both `page` (1-indexed PDF page) and `document_id`/`source`/`category`/`year` (use `"unknown"` if year is absent—never fabricate). Note: if a paragraph spans a page boundary, small overlap or page-range metadata (`page: 12`, `page_end: 13`) avoids truncated sentences without losing traceability.

6. **Duplicate / Stale Chunks on Re-Indexing:**
   - *Mitigation:* Compute a SHA-256 content hash per source PDF and store `doc_hash` in metadata (or in a local manifest). On update: delete existing vectors where `metadata["source"] == filename` before inserting updated chunks, and skip unchanged files.

---

## 2. Retrieval & Similarity Threshold Calibration in ChromaDB

### Critical Stack & Distance Pitfalls

1. **Deprecated Embedding Model & Package Pitfall (CRITICAL):**
   - `text-embedding-004` and legacy `embedding-001` were **shut down on January 14, 2026** (API calls return `404 Not Found`). Use **`gemini-embedding-001`** via `langchain_google_genai.GoogleGenerativeAIEmbeddings`.
   - `gemini-embedding-001` defaults to **3072 dimensions** (and supports Matryoshka `output_dimensionality`, e.g., `768`, if smaller vectors are desired). **Never** mix vectors from different models or dimensions in the same Chroma collection—changing models requires a full rebuild.
   - Use **asymmetric task types**: `task_type="RETRIEVAL_DOCUMENT"` when building the index, and `task_type="RETRIEVAL_QUERY"` at query time. Mixing them degrades retrieval precision.
   - Import `Chroma` from **`langchain_chroma`**, not the legacy `langchain_community.vectorstores`.

2. **ChromaDB's Default L2 Distance Trap:**
   - *What goes wrong:* If `collection_metadata` is omitted, Chroma defaults to **`hnsw:space="l2"`** (Euclidean distance). LangChain's `similarity_search_with_relevance_scores` then applies `_euclidean_relevance_score_fn`:
     $$\text{relevance} = 1.0 - \frac{d_{L2}}{\sqrt{2}}$$
     If vectors are not strictly unit-normalized or distances exceed $\sqrt{2}$, scores turn **negative**, silently breaking `score_threshold` filters.
   - *Mitigation:* Explicitly set cosine space when creating the collection:
     ```python
     from langchain_chroma import Chroma

     vectorstore = Chroma(
         collection_name="uin_knowledge_base",
         persist_directory="./vectorstore",
         embedding_function=query_embeddings,
         collection_metadata={"hnsw:space": "cosine"},
     )
     ```
     With `"cosine"`, Chroma returns `cosine_distance = 1 - cosine_similarity` in `[0, 2]`, and LangChain's `_cosine_relevance_score_fn` maps `1.0 - distance` cleanly into `[-1, 1]` (practically `[0, 1]` for text embeddings). Note: `hnsw:space` cannot be altered on an existing collection—delete and rebuild `vectorstore/` if migrating from L2.

### Empirical Threshold Calibration (No Arbitrary Magic Numbers)

Do **not** hardcode `0.7` or `0.8` without testing—score distributions vary sharply by embedding model (`gemini-embedding-001` often clusters relevant matches in a tighter band than older models) and Indonesian query phrasing.

**Calibration Protocol (run in Phase 3/4 before locking defaults):**
1. Assemble a **30-query calibration slice**: 20 in-domain Bahasa Indonesia questions (mix of formal and casual student phrasing) + 10 out-of-domain / unanswerable campus questions (e.g., *"Siapa rektor UGM?"*, *"Menu kantin hari ini?"*, *"Nilai IPK saya berapa?"*).
2. Run `vectorstore.similarity_search_with_relevance_scores(q, k=4)` (and log raw `similarity_search_with_score` distances).
3. Record the **top-1 score** and **all top-4 scores** for both groups:
   - Plot/compare the **In-Domain Top-1 distribution** vs. **Out-of-Domain Top-1 distribution**.
   - Set the threshold $\tau$ in the separation gap between the in-domain lower tail (e.g., 5th–10th percentile of true positives) and out-of-domain upper tail (e.g., 95th percentile of false positives).
4. **Two-tier threshold pattern:**
   - `score < τ_reject`: Hard abstention—return fallback directly without calling Gemini.
   - `τ_reject <= score < τ_warn`: Pass chunks to Gemini, **with** an explicit prompt instruction to verify whether the context actually answers the specific question (catching "topically similar but factually missing" queries, e.g., asking for 2027 dates when only 2026 PDFs exist).
5. **UI Rule:** Do **not** expose raw similarity scores to student users (`PRD.md` Section 8.3); keep them in debug logs and evaluation artifacts only.

### Dense-Only Blind Spot (Indonesian Codes & Exact Terms)
Pure semantic vector search can miss exact regulation numbers (`SK Nomor 123/2025`) or rare acronyms. If calibration shows misses on exact-match queries, add lightweight metadata pre-filtering (`category`, `year`) or a simple BM25/keyword rerank over top-N candidates (`k=10` -> rerank/filter to `4`) rather than jumping to complex infrastructure.

---

## 3. Citation Grounding & Hallucination Prevention

### Pitfalls & Architectural Mitigations

1. **History Polluting Retrieval & Overriding Document Facts:**
   - *What goes wrong:* Passing raw multi-turn chat history directly into a single prompt causes two failures: (a) follow-up queries like *"Kalau syaratnya apa?"* retrieve garbage when embedded verbatim, and (b) earlier assistant guesses or user premises (*"Bukannya batas UKT tanggal 30?"*) leak into later turns and override official PDF rules.
   - *Mitigation:* Use a **two-step conversational pipeline**:
     - **Step 1 (Query Contextualization):** Use Gemini to rewrite `{chat_history} + {user_input}` into a standalone Bahasa Indonesia search query (explicitly instructing it to respect topic switches/overrides like *"lupakan yang tadi"* and **never** inject unverified facts from prior answers as retrieval assertions).
     - **Step 2 (Fresh Retrieval + Isolated Grounding):** Always execute retrieval against ChromaDB for every factual turn. In the final answer prompt, explicitly instruct Gemini: *"Riwayat percakapan hanya untuk memahami maksud pertanyaan. Semua fakta, tanggal, syarat, dan prosedur WAJIB berasal hanya dari KONTEN DOKUMEN di bawah, bukan dari riwayat percakapan."*

2. **Phantom or Unselected Citations ("Retrieved != Used"):**
   - *What goes wrong:* Displaying all Top-4 retrieved chunks under *"Sumber:"* even when Gemini only used chunk #1—or worse, letting Gemini hallucinate plausible-sounding filenames/page numbers (`Pedoman_Akademik.pdf, halaman 99`).
   - *Mitigation (ID-Tagged Grounding + Deterministic Citation Filtering):*
     1. Label each chunk deterministically before sending to Gemini:
        ```text
        [S1] Dokumen: Pedoman_Akademik_2026.pdf | Kategori: akademik | Tahun: 2026 | Halaman: 12 | Bagian: Cuti Akademik
        <isi chunk>
        ```
     2. Instruct Gemini to cite **only** using exact bracket tags (`[S1]`, `[S2]`) inline for every factual claim, and forbid inventing document names or page numbers.
     3. In `response_handler.py`, extract all `[S\d+]` tags via regex from Gemini's output, map them back to the Python metadata dict for the retrieved chunks, strip/reject any invalid tag IDs not in `{S1..Sk}`, and render the *"Sumber:"* list **exclusively** from the cited tags. (Fallback: if Gemini answers factually without inline tags despite instructions, log a warning and attach only chunks passing threshold—or enforce retry/structured output).

3. **Conflicting Documents (Old vs. New Policies / Cross-Document Contradictions):**
   - *What goes wrong:* When two PDFs state different deadlines or requirements (e.g., 2024 vs. 2026 calendar, or university-wide vs. faculty-specific juknis), LLMs tend to silently pick one or blend both into a false hybrid.
   - *Mitigation:*
     - Inject `year`, `category`, and `source` prominently in every `[S#]` header.
     - Add an explicit conflict-resolution rule in the system prompt: *"Jika terdapat perbedaan informasi antar sumber: (1) jika tahun/tanggal keberlakuan eksplisit tercantum, utamakan dokumen terbaru sambil tetap menyebutkan dokumen pembandingnya; (2) jika status keberlakuan atau tahun tidak jelas/sama, nyatakan secara terbuka bahwa sumber memberikan informasi berbeda dan tampilkan kedua referensi beserta halamannya."*

4. **Gemini Parametric Memory Leakage & Temperature Trap:**
   - *What goes wrong:* Gemini 3.0+ defaults `temperature` to `1.0` if unset, increasing creative extrapolation. Even at low temperature, Gemini knows generic Indonesian university rules (e.g., standard SKS limits) and will fill gaps unless constrained.
   - *Mitigation:* Explicitly set `temperature=0.0` (or `0.1`), enforce the pre-LLM threshold gate (skipping the LLM when no chunk meets $\tau_{reject}$), and pair with a strict Bahasa Indonesia refusal template when context lacks specific numbers, dates, or procedures.

---

## 4. Evaluation Methodology: LLM-Only vs. LLM+RAG

### Experimental Isolation (Fair A/B Setup)

- **Identical inputs:** Run the exact same 40–50 questions (`data/evaluation/questions.json`) through:
  - **Experiment A (LLM-Only):** Same Gemini model, same `temperature=0.0`, domain system prompt, **no** ChromaDB context.
  - **Experiment B (LLM+RAG):** Same Gemini model, same `temperature=0.0`, RAG grounding prompt + ChromaDB Top-4 + calibrated threshold.
- **Stratified dataset (40–50 questions per `PRD.md`):** Akademik (10), Administrasi (10), Kalender Akademik (5–10), Beasiswa & Kemahasiswaan (10), Out-of-Domain / Ambiguous / Unanswerable (5–10). Every in-domain question needs a verified `ground_truth` answer + `expected_sources` (document + page).

### Metric Definitions & The LLM-Only Evaluation Trap

| Metric | Applies To | How to Measure Accurately | Key Pitfall to Avoid |
| :--- | :--- | :--- | :--- |
| **Context Precision** | Exp B (RAG) | Fraction of retrieved chunks relevant to the ground-truth answer, rank-weighted (relevant chunks ranked #1–#2 score higher than #4). | Don't treat "same topic" as relevant; a chunk about *beasiswa KIP* is irrelevant noise if the question asks about *beasiswa Bank Indonesia*. |
| **Context Recall** | Exp B (RAG) | Fraction of atomic facts in `ground_truth` present in the retrieved Top-K context. | Evaluate against **untruncated retrieved chunks**, not just final answer; low recall pinpoints chunking/embedding failures rather than LLM failure. |
| **Faithfulness** | Exp B (RAG) *(adapted for Exp A)* | **Exp B:** `supported_claims / total_claims` inferred strictly from retrieved context. **Exp A:** LLM-Only has *no* retrieved context—measure **Factual Correctness / Ground-Truth Accuracy** (and **Hallucination Rate**: fabricated campus dates/rules) against `ground_truth.json` instead! | Running standard RAGAS Faithfulness on LLM-Only produces `N/A` or meaningless scores because there is no context window. Report **Faithfulness** for RAG alongside **Factual Accuracy & Hallucination Rate** for both A and B. |
| **Answer Relevance** | Exp A & B | How directly and completely the answer addresses the user's question without off-topic fluff or evasive filler. | On **Out-of-Domain (N/A)** questions, an ideal system *refuses*—standard semantic-similarity Answer Relevance can unfairly penalize valid refusals. |
| **Refusal / Abstention Accuracy** | Exp A & B (OOD subset) | Binary/graded check on the 5–10 OOD/unanswerable questions: did the system refuse honestly instead of guessing? | Separating OOD questions from in-domain averages prevents a 100% refusal rate from skewing Answer Relevance downward. |
| **Response Time** | Exp A & B | Log wall-clock latency decomposed into `retrieval_ms`, `llm_ms`, and `total_ms` (report **Median/P50**, **P95**, and Mean). Exclude cold model/DB init or report warm vs. cold separately. | API rate-limit retries or cold Chroma initialization can distort single-run averages; run sequential steady-state timing with clear timestamps. |

### Human Rubric (Primary) + LLM-as-a-Judge (Secondary)

Per `PRD.md`, **human evaluation is the primary authority**, supported by LLM-as-a-Judge:

1. **Human Evaluation Protocol (Blind A/B):**
   - Strip system labels (`Model X` / `Model Y`, randomized order per question) so evaluators don't favor RAG by expectation.
   - Score 1–5 on an explicit Bahasa Indonesia rubric across 4 dimensions:
     - **Akurasi Faktual & Grounding (1–5):** 1 = fakta salah/mengarang tanggal/prosedur; 3 = inti benar tapi detail kurang tepat; 5 = sepenuhnya akurat sesuai dokumen resmi.
     - **Relevansi & Kelengkapan (1–5):** Seberapa langsung dan lengkap menjawab pertanyaan mahasiswa.
     - **Kualitas Sitasi / Transparansi (1–5):** 1 = sitasi fiktif atau salah halaman; 5 = seluruh klaim faktual merujuk dokumen & halaman yang tepat (atau menolak dengan jujur bila OOD).
     - **Kejelasan Bahasa Indonesia (1–5):** Jelas, terstruktur, tidak ambigu bagi mahasiswa.
   - Have 2+ team members independently score an overlapping 15-question subset to check agreement before splitting the remaining dataset.

2. **LLM-as-a-Judge Protocol:**
   - Use a capable judge model at `temperature=0.0` with structured JSON output (`score`, `claims_supported`, `claims_total`, `reasoning`) and Bahasa Indonesia few-shot examples—including explicit instructions on how to score OOD refusals.
   - **Calibration check:** Measure correlation (e.g., Spearman/Pearson or exact/±1 agreement) between LLM-as-a-Judge and human rubric scores on a 10–15 question pilot set before trusting automated scores across all 50 questions.
   - Export all per-question raw predictions, retrieved chunk IDs/scores, human scores, judge scores, and latency breakdowns to CSV/JSON in `evaluation/results/` for reproducible charts and scientific poster tables.

---

## Quick Phase Mapping (Actionable Takeaways)

| Project Phase | Priority Safeguard to Implement |
| :--- | :--- |
| **Phase 1 (Setup)** | Pin `langchain-chroma`, `langchain-google-genai`, `pymupdf`; configure `gemini-embedding-001` (never `text-embedding-004`) + active Gemini chat model in `.env`. |
| **Phase 2 (Ingestion)** | Build scan detector (`is_scanned_page`), header/footer block filter or `pymupdf4llm`, Markdown table preservation, de-hyphenation, and 1-indexed PDF page + rolling section metadata. |
| **Phase 3 (Vector DB)** | Explicitly set `collection_metadata={"hnsw:space": "cosine"}`, `task_type="RETRIEVAL_DOCUMENT"`, and SHA-256 `source` deduplication/update script. |
| **Phase 4 (RAG Engine)** | Use `task_type="RETRIEVAL_QUERY"`, calibrate `score_threshold` on 30 real/OOD queries, add standalone query rewriter, `[S#]` citation filtering, conflict prompt rules, and `temperature=0.0`. |
| **Phase 6 (Evaluation)** | Separate In-Domain vs. OOD Abstention metrics; evaluate LLM-Only with Factual Correctness & Hallucination Rate; blind-score Human Rubric + calibrated LLM-as-a-Judge; log decomposed latencies. |
