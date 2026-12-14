"""Per-page chunking with metadata passthrough (KB-01)."""

from __future__ import annotations

from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SEPARATORS = ["\nBAB ", "\nPasal ", "\n\n", "\n", ". ", " ", ""]


def chunk_page(
    text: str,
    base_metadata: dict,
    chunk_size: int,
    chunk_overlap: int,
    start_index: int = 0,
) -> list[dict]:
    """Split one page's text into chunk records carrying `base_metadata`."""
    if not text.strip():
        return []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=CHUNK_SEPARATORS,
        keep_separator=True,
        length_function=len,
    )
    return [
        {**base_metadata, "text": piece, "chunk_index": start_index + i}
        for i, piece in enumerate(splitter.split_text(text))
    ]


def chunk_document(doc: dict, chunk_size: int, chunk_overlap: int) -> list[dict]:
    """Chunk every page of a loaded document, carrying chunk_index across pages."""
    records: list[dict] = []
    index = 0
    base = {key: doc[key] for key in ("document_id", "source", "category", "year")}
    for page in doc["pages"]:
        page_metadata = {
            **base,
            "page": page["page"],
            "section": page.get("section", ""),
        }
        page_chunks = chunk_page(
            page["text"], page_metadata, chunk_size, chunk_overlap, start_index=index
        )
        index += len(page_chunks)
        records.extend(page_chunks)
    return records
