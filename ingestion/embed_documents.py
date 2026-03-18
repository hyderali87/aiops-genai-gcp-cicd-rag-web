from __future__ import annotations

from typing import Dict, Iterable, List

from app.embeddings import embed_many


def attach_embeddings(project_id: str, region: str, model: str, chunks: Iterable[Dict]) -> List[Dict]:
    items = list(chunks)
    vectors = embed_many(project_id, region, model, [item["text"] for item in items])
    enriched = []
    for item, vector in zip(items, vectors):
        row = dict(item)
        row["embedding"] = vector
        enriched.append(row)
    return enriched
