# UIN Student Assistant
## Asisten Informasi Akademik & Kemahasiswaan Berbasis RAG

[![Streamlit App](https://static.streamlit.io/badges/streamlit-badge-dark.svg)](http://localhost:8501)

---

### 🤖 Chatbot RAG untuk Mahasiswa UIN

**UIN Student Assistant** adalah chatbot conversational berbasis Retrieval-Augmented Generation (RANG) yang dirancang membantu mahasiswa Aktif UIN Sunan Gunung Djati Bandung menemukan informasi akademik dan kemahasiswaan dari dokumen PDF resmi kampus. rather than manually browsing 30+ PDF terdistribusi, mahasiswa cukup mengajukan pertanyaan dalam Bahasa Indonesia dan menerima jawaban yang di grounding dengan sitasi dokumen dan nomor halaman yang spesifik.

---

### ✨ Fitur Utama

| Fitur | Deskripsi |
|-------|-----------|
| **💬 Antarmuka Chat Streamlit** | Antarmuka modern dengan header "UIN Student Assistant", area chat, input pesan, dan tombol "New Chat" |
| **📚 Pengetahuan dari PDF** | 32+ PDF resmi covering akademik, kemahasiswaan, beasiswa, dan administrasi |
| **🔍 Retrieval Semantik** | Pencarian Top-K (default K=4) dengan similarity score dan threshold kalibrasi |
| **📄 Sitasi Otomatis** | Setiap jawban mencantumkan nama dokumen dan nomor halaman yang sebenarnya digunakan |
| **⚠️ Fallback Terintegrasi** | Jawaban honesto ketika evidence tidak cukup, dengan penutup domain yang jelas |
| **💾 Memori Sesi** | Riwayat chat tersimpan per sesi, bisa direset dengan tombol New Chat |
| **🌐 Bahasa Indonesia** | Sistem prompt ketat untuk domain kampus, penolakan domain, dan penanganan kasus ambiguous |

---

### 🚀 Quick Start

```bash
# 1. Buat virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# 2. Install dependensi
pip install --upgrade pip
pip install -r requirements.txt

# 3. Konfigurasi environment
copy .env.example .env
# Isi GOOGLE_API_KEY di file .env

# 4. Bangun knowledge base
.\.venv\Scripts\python.exe scripts\build_knowledge_base.py

# 5. Jalankan app Streamlit
.\.venv\Scripts\streamlit run app.py
```

Aplikasi akan tersedia di `http://localhost:8501`.

---

### 📁 Struktur Direktori

```
├── app.py                      # Entry-point Streamlit
├── config/                     # Konfigurasi environment-backed (settings.py)
├── data/
│   ├── raw/                    # PDF asli (akademik, kemahasiswaan, beasiswa, administrasi)
│   ├── processed/              # Dokumen hasil ekstraksi & pembersihan
│   └── evaluation/             # Dataset evaluasi Phase 6
├── vectorstore/                # Persistent ChromaDB (Cosine similarity)
├── src/                        # Modul pipeline RAG (Phases 2-4)
│   ├── embeddings.py
│   ├── retriever.py
│   ├── chatbot.py
│   ├── prompts.py
│   └── response_handler.py
├── evaluation/
│   ├── questions.json          # 40-50 soal ground-truth (Phase 6)
│   ├── ground_truth.json     # Answer keys dengan document references
│   ├── evaluator.py          # Logika eksperimen A (LLM Only) vs B (LLM + RAG)
│   └── results/                # Output CSV/JSON comparative metrics
├── scripts/                    # CLI utilities (setup, ingestion, verification)
├── tests/                      # Pytest suite
├── .env.example                # Template variabel environment
└── requirements.txt            # Pinned active dependencies
```

---

### 🛠 Teknologi Stack

| Layer | Technology |
|-------|-----------|
| **LLM** | Google Gemini via `langchain-google-genai` (`gemini-3.5-flash-lite`) |
| **Embeddings** | `gemini-embedding-001` dengan `task_type="RETRIEVAL_DOCUMENT"` / `"RETRIEVAL_QUERY"` |
| **Vector DB** | ChromaDB persistent, `hnsw:space="cosine"` |
| **Framework** | LangChain, PyMuPDF (`pymupdf`), Streamlit >= 1.68.0 |
| **Text Processing** | `langchain-text-splitters` (RecursiveCharacterTextSplitter, 1000/150) |
| **Environment** | `python-dotenv`, `.env` (gitignored), `.env.example` |

**Avoid:** `text-embedding-004`, `gemini-2.5-flash`, `google-generativeai`, `langchain_community.vectorstores.Chroma` (deprecated).

---

### 📊 Evaluasi (Phase 6)

Proyek ini mencakup evaluasi komparatif antara **Experiment A (LLM Only)** vs **Experiment B (LLM + RAG)** across 5 metrics:

- **Answer Relevance** — relevance pertanyaan terhadap jawaban
- **Faithfulness** — seberapa kuantum jawaban grounded pada konteks
- **Context Precision** — presisi chunk retrieved yang relevan
- **Context Recall** — recall seberapa banyak relevant chunk ditemukan
- **Response Time** — waktu respons dari generate jawaban

Hasil evaluasi disimpan ke `evaluation/results/` dengan CSV/JSON dan chart perbandingannya.

---

### 📦 Dependencies (Pinned)

```
langchain-google-genai>=4.6.0
langchain-chroma>=1.2.0
chromadb>=1.5.9
langchain-text-splitters>=1.2.0
pymupdf>=2.2.0
streamlit>=1.68.0
python-dotenv>=1.2.4
```

---

### 📜 Lisensi

Proyek ini dibuat untuk keperluan akademik dan layanan mahasiswa UIN Sunan Gunung Djati Bandung.

---

### 👨‍💻 Tim Pengembang

- **3 anggota**, UAS Data Science Big Project

---

### 📞 Kontak

Untuk pertanyaan atau kontribusi, hubungi tim pengembangan proyek atau buat issues di repository GitHub.

---

**⚡ Built with Python, Streamlit, and Google Gemini — RAG-first architecture, never fine-tuned LLM.**