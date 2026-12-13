# Project State: UIN Student Assistant

**Current Phase:** Phase 1 Planned (Ready for Execution)  
**Current Milestone:** v1.0 MVP  
**Last Updated:** 2026-12-13

## Active Context

- Project initialized from [PRD.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/PRD.md) via `/gsd-new-project --auto`.
- Workflow preferences saved in [config.json](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/config.json) (`mode: yolo`, `depth: standard`, `model_profile: balanced`, `research: true`).
- Domain research completed in [STACK.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/research/STACK.md) and [ARCHITECTURE_AND_PITFALLS.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/research/ARCHITECTURE_AND_PITFALLS.md).
- 23 v1 requirements mapped across 7 phases in [ROADMAP.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/ROADMAP.md).

## Key Decisions Locked

1. **Active Stack:** Python 3.11–3.13, `langchain-google-genai>=4.6.0` (`gemini-3.5-flash-lite` + `gemini-embedding-001`), `langchain-chroma>=1.2.0`, `chromadb>=1.5.9` (`hnsw:space="cosine"`), `pymupdf>=2.2.0`, `streamlit>=1.68.0`.
2. **Avoided Deprecated APIs:** No `text-embedding-004`, no `gemini-2.5-flash`, no `google-generativeai`, no `langchain_community.vectorstores.Chroma`.
3. **Architecture:** Offline indexing scripts strictly separated from runtime Streamlit app; empirical calibration of similarity thresholds before locking values.

## Next Step

Run `/gsd-execute-phase 1` to execute [01-01-PLAN.md](file:///E:/.01-MyDocument/.03-Coding/Chatbot/RAGchatbot-layanan_kemahasiswaan_uinsgd/.planning/phases/01-project-setup/01-01-PLAN.md).
