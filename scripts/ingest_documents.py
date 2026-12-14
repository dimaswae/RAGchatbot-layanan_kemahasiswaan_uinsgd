"""Offline ingestion CLI: raw PDFs -> cleaned chunk records under data/processed/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import get_settings  # noqa: E402
from src.chunking import chunk_document  # noqa: E402
from src.pdf_loader import discover_pdfs, load_pdf  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw PDFs into chunk records.")
    parser.add_argument("--source-dir", default=None, help="Directory of source PDFs.")
    parser.add_argument("--output-dir", default=None, help="Directory for processed output.")
    parser.add_argument("--dry-run", action="store_true", help="List PDFs without writing output.")
    args = parser.parse_args()

    settings = get_settings(require_api_key=False)
    source_dir = Path(args.source_dir) if args.source_dir else settings.data_raw_dir
    output_dir = Path(args.output_dir) if args.output_dir else settings.data_processed_dir

    pdfs = discover_pdfs(source_dir)
    if not pdfs:
        print(f"Ingestion failed: no PDFs found under {source_dir}.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"Dry run: {len(pdfs)} PDFs found under {source_dir}.")
        return 0

    records: list[dict] = []
    failures: list[dict] = []
    scanned_pages: list[dict] = []
    processed = 0
    for path in pdfs:
        try:
            document = load_pdf(path)
            records.extend(chunk_document(document, settings.chunk_size, settings.chunk_overlap))
            scanned_pages.extend(
                {"source": document["source"], "page": page}
                for page in document["scanned_pages"]
            )
            processed += 1
        except Exception as exc:  # noqa: BLE001 - isolate each untrusted file
            failures.append({"source": path.name, "error": str(exc)})

    if processed == 0:
        print(f"Ingestion failed: {len(pdfs)} PDFs found, none processed.", file=sys.stderr)
        return 1

    chunks_dir = output_dir / "chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    with (chunks_dir / "chunks.jsonl").open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    report = {
        "documents_found": len(pdfs),
        "documents_processed": processed,
        "documents_failed": len(failures),
        "chunk_count": len(records),
        "failures": failures,
        "scanned_pages": scanned_pages,
    }
    (output_dir / "ingestion_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )

    print(
        f"Ingestion complete: {processed} documents, {len(records)} chunks, "
        f"{len(failures)} failures."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
