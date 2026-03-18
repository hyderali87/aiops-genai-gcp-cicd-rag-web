from __future__ import annotations

import argparse
import json
from pathlib import Path

from ingestion.chunk_documents import chunk_document
from ingestion.embed_documents import attach_embeddings
from ingestion.parse_documents import iter_documents


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-store", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--embedding-model", default="text-embedding-005")
    parser.add_argument("--chunk-size", type=int, default=1200)
    parser.add_argument("--overlap", type=int, default=150)
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_store = Path(args.output_store)
    output_store.parent.mkdir(parents=True, exist_ok=True)

    all_chunks = []
    for doc in iter_documents(input_dir):
        all_chunks.extend(
            list(chunk_document(doc, chunk_size=args.chunk_size, overlap=args.overlap))
        )

    enriched = attach_embeddings(
        project_id=args.project_id,
        region=args.region,
        model=args.embedding_model,
        chunks=all_chunks,
    )

    with output_store.open("w", encoding="utf-8") as handle:
        for row in enriched:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Wrote {len(enriched)} chunks to {output_store}")


if __name__ == "__main__":
    main()
