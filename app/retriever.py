from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import load_settings
from app.embeddings import embed_text


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _row_matches_filter(row: Dict[str, Any], metadata_filter: Optional[Dict[str, Any]]) -> bool:
    if not metadata_filter:
        return True
    metadata = row.get("metadata", {}) or {}
    for key, expected in metadata_filter.items():
        if metadata.get(key) != expected:
            return False
    return True


def _load_local_store(path: str) -> List[Dict[str, Any]]:
    store_path = Path(path)
    if not store_path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    with store_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                rows.append(json.loads(stripped))
    return rows


def retrieve_context(query: str, top_k: Optional[int] = None, metadata_filter: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    settings = load_settings()
    effective_top_k = top_k or settings.default_top_k

    if settings.vector_backend != "local-jsonl":
        raise NotImplementedError(
            "This package ships with local-jsonl retriever support. Swap this adapter with Vertex AI Search or Vector Search for production scale."
        )

    rows = _load_local_store(settings.vector_store_path)
    if not rows:
        return {"chunks": [], "summary": {"backend": settings.vector_backend, "count": 0}}

    filtered = [row for row in rows if _row_matches_filter(row, metadata_filter)]
    if not filtered:
        return {"chunks": [], "summary": {"backend": settings.vector_backend, "count": 0, "filtered": True}}

    query_vector = embed_text(settings.project_id, settings.region, settings.embedding_model, query)
    scored = []
    for row in filtered:
        score = _cosine_similarity(query_vector, row.get("embedding", []))
        row_copy = dict(row)
        row_copy["score"] = score
        scored.append(row_copy)

    ranked = sorted(scored, key=lambda item: item.get("score", 0.0), reverse=True)[:effective_top_k]
    return {
        "chunks": ranked,
        "summary": {
            "backend": settings.vector_backend,
            "candidate_count": len(filtered),
            "returned_count": len(ranked),
        },
    }


def format_chunks_as_context(chunks: List[Dict[str, Any]]) -> str:
    if not chunks:
        return ""
    parts = []
    for idx, chunk in enumerate(chunks, start=1):
        metadata = chunk.get("metadata", {}) or {}
        title = metadata.get("source_name") or metadata.get("source") or f"chunk-{idx}"
        header = f"[Chunk {idx} | Source: {title}]"
        extras = []
        for key in ("service_name", "environment", "document_type", "team", "platform", "component"):
            if metadata.get(key):
                extras.append(f"{key}={metadata.get(key)}")
        if extras:
            header += " [" + ", ".join(extras) + "]"
        parts.append(f"{header}\n{chunk.get('text', '').strip()}")
    return "\n\n".join(parts)
